"""Policy Agent Tools.

All cap mathematics are delegated to calculate_reimbursement()
(reimbursement_agent_tools.py) — the single source of truth.
This file only adds policy-specific rules on top:
  - alcohol keyword detection
  - receipt requirement thresholds
  - manager/VP approval thresholds
"""

import math

from config.constants import (
    APPROVAL_REQUIRED_THRESHOLD,
    CURRENCY_RATES,
    EXPENSE_LIMITS,
    RECEIPT_THRESHOLD,
    VALID_CATEGORIES,
)
from tools.reimbursement_agent_tools import calculate_reimbursement
from tools.support.policy_catalog import POLICY_DETAILS

# Keywords that make a meal non-reimbursable
_ALCOHOL_KEYWORDS = frozenset(
    {"alcohol", "beer", "wine", "cocktail", "bar", "liquor", "spirits", "whiskey", "vodka"}
)

# Categories that always require a receipt regardless of amount
_ALWAYS_RECEIPT_CATEGORIES = frozenset({"hotel", "flight", "conference", "training"})


# ── Single-item policy validation ─────────────────────────────────────────────

def validate_expense_policy(
    category: str,
    amount: float,
    description: str,
    currency: str = "USD",
    num_days: int = 1,
) -> dict:
    """Validate one expense item against company policy.

    Delegates all cap mathematics to calculate_reimbursement() so that
    policy limits are defined in exactly one place.  This function then
    applies additional policy rules (alcohol ban, receipt and approval
    thresholds) on top of the cap result.

    Args:
        category:    Expense category (meals, hotel, flight, transportation, …).
        amount:      Expense amount in the given currency.
        description: Free-text description — checked for alcohol keywords.
        currency:    ISO currency code (default USD).
        num_days:    Trip duration; activates per-day limits for meals and hotel.

    Returns:
        dict: is_compliant, reimbursable_amount, policy_notes,
              requires_receipt, requires_approval.
    """
    category = category.lower().strip()

    # ── Input validation ──────────────────────────────────────────────────────
    try:
        amount = float(amount)
        num_days = int(num_days)
    except (TypeError, ValueError):
        return {
            "status": "error",
            "is_compliant": False,
            "policy_notes": "amount must be numeric and num_days must be an integer.",
            "reimbursable_amount": 0.0,
        }
    if not math.isfinite(amount) or amount <= 0:
        return {
            "status": "error",
            "is_compliant": False,
            "policy_notes": "amount must be a positive finite number.",
            "reimbursable_amount": 0.0,
        }
    if num_days <= 0:
        return {
            "status": "error",
            "is_compliant": False,
            "policy_notes": "num_days must be positive.",
            "reimbursable_amount": 0.0,
        }

    currency = currency.upper().strip()
    if currency not in CURRENCY_RATES:
        return {
            "status": "error",
            "is_compliant": False,
            "policy_notes": f"Unsupported currency '{currency}'.",
            "reimbursable_amount": 0.0,
        }
    if category not in VALID_CATEGORIES:
        return {
            "status": "error",
            "is_compliant": False,
            "category": category,
            "amount": amount,
            "reimbursable_amount": 0.0,
            "policy_notes": (
                f"Invalid category '{category}'. "
                f"Valid categories: {', '.join(VALID_CATEGORIES)}"
            ),
            "requires_receipt": False,
            "requires_approval": False,
        }

    # ── Delegate cap math to the single source of truth ──────────────────────
    calc = calculate_reimbursement(category, amount, currency, num_days)
    if calc["status"] != "success":
        return {
            "status": "error",
            "is_compliant": False,
            "policy_notes": calc.get("message", "Reimbursement calculation failed."),
            "reimbursable_amount": 0.0,
        }

    amount_usd = calc["amount_usd"]
    reimbursable = calc["reimbursable_amount"]
    is_compliant = calc["deduction"] == 0.0
    notes = []

    if not is_compliant:
        limit = calc["policy_limit"]
        notes.append(
            f"{category.capitalize()} limit is ${limit:.2f}. "
            f"Submitted ${amount_usd:.2f}, reimbursable ${reimbursable:.2f}."
        )

    # ── Alcohol ban (meals only) ──────────────────────────────────────────────
    if category == "meals" and any(kw in description.lower() for kw in _ALCOHOL_KEYWORDS):
        is_compliant = False
        reimbursable = 0.0
        notes.append("Alcohol expenses are not reimbursable per company policy.")

    # ── Receipt and approval thresholds ──────────────────────────────────────
    requires_receipt = (
        category in _ALWAYS_RECEIPT_CATEGORIES or amount_usd >= RECEIPT_THRESHOLD
    )
    requires_approval = amount_usd >= APPROVAL_REQUIRED_THRESHOLD

    return {
        "status": "success",
        "is_compliant": is_compliant,
        "category": category,
        "amount": round(amount, 2),
        "amount_usd": amount_usd,
        "reimbursable_amount": round(reimbursable, 2),
        "policy_limit": calc["policy_limit"],
        "policy_notes": " | ".join(notes) if notes else "Expense is within policy limits.",
        "requires_receipt": requires_receipt,
        "requires_approval": requires_approval,
        "currency": currency,
    }


# ── Receipt helper ────────────────────────────────────────────────────────────

def check_receipt_requirement(category: str, amount: float) -> dict:
    """Check whether a receipt is required for a given expense.

    Consistent with the thresholds used inside validate_expense_policy.

    Args:
        category: Expense category.
        amount:   Expense amount in USD.

    Returns:
        dict: receipt_required (bool) and the reason string.
    """
    category = category.lower().strip()
    required = (
        category in _ALWAYS_RECEIPT_CATEGORIES or amount >= RECEIPT_THRESHOLD
    )
    if category in _ALWAYS_RECEIPT_CATEGORIES:
        reason = f"Receipts are always required for {category} expenses."
    elif amount >= RECEIPT_THRESHOLD:
        reason = f"Receipts required for amounts at or above ${RECEIPT_THRESHOLD:.2f}."
    else:
        reason = f"Receipts optional for {category} under ${RECEIPT_THRESHOLD:.2f}."

    return {
        "status": "success",
        "category": category,
        "amount": amount,
        "receipt_required": required,
        "reason": reason,
    }


# ── Policy details lookup ─────────────────────────────────────────────────────

def get_policy_details(category: str) -> dict:
    """Return the full policy description for an expense category.

    Args:
        category: Expense category to look up.

    Returns:
        dict: limit_usd, limit_description, rules list, is_per_day flag,
              receipt_threshold, approval_threshold.
    """
    category = category.lower().strip()
    if category not in POLICY_DETAILS:
        return {
            "status": "error",
            "message": (
                f"No policy found for '{category}'. "
                f"Valid categories: {', '.join(VALID_CATEGORIES)}"
            ),
        }

    policy = POLICY_DETAILS[category]
    return {
        "status": "success",
        "category": category,
        "limit_usd": EXPENSE_LIMITS.get(category, 0),
        "limit_description": policy["limit"],
        "rules": policy["rules"],
        "is_per_day": policy["per_day"],
        "receipt_threshold": RECEIPT_THRESHOLD,
        "approval_threshold": APPROVAL_REQUIRED_THRESHOLD,
    }


# ── Multi-item claim validation ───────────────────────────────────────────────

def validate_claim_summary(items: list, employee_id: str = None) -> dict:
    """Validate a full expense claim (multiple items) against company policy.

    Calls validate_expense_policy() per item — no duplicate cap logic.
    Aggregates compliance flags, receipt requirements, and totals.

    Each item dict should contain:
        category    (required)
        amount      (required)
        description (optional, used for alcohol check)
        currency    (optional, default USD)
        num_days    (optional, default 1)
        has_receipt (optional bool, default False)

    Args:
        items:       List of expense item dicts.
        employee_id: Reserved for future per-employee limit checks.

    Returns:
        dict: validated_items list, totals, missing_receipts, recommendation.
    """
    if not items:
        return {"status": "error", "message": "No expense items provided."}

    validated_items: list = []
    total_amount = 0.0
    total_reimbursable = 0.0
    all_compliant = True
    requires_approval = False
    missing_receipts: list = []

    for i, item in enumerate(items, start=1):
        category = str(item.get("category", "")).lower().strip()
        amount = item.get("amount", 0)
        description = str(item.get("description", ""))
        num_days = item.get("num_days", 1)
        has_receipt = bool(item.get("has_receipt", False))
        currency = item.get("currency", "USD")

        result = validate_expense_policy(
            category, amount, description,
            currency=currency, num_days=num_days,
        )

        amount_usd = result.get("amount_usd", 0.0)
        reimb = result.get("reimbursable_amount", 0.0)
        total_amount += amount_usd
        total_reimbursable += reimb

        if not result.get("is_compliant"):
            all_compliant = False
        if result.get("requires_receipt") and not has_receipt:
            missing_receipts.append(f"Item {i} ({category}): receipt required")
        if result.get("requires_approval"):
            requires_approval = True

        validated_items.append({
            "item_index": i,
            "category": category,
            "amount": amount,
            "amount_usd": round(amount_usd, 2),
            "reimbursable_amount": round(reimb, 2),
            "is_compliant": result.get("is_compliant", False),
            "policy_notes": result.get("policy_notes", ""),
        })

    # Whole-claim approval threshold
    if total_amount >= APPROVAL_REQUIRED_THRESHOLD:
        requires_approval = True

    total_amount = round(total_amount, 2)
    total_reimbursable = round(total_reimbursable, 2)

    return {
        "status": "success",
        "validated_items": validated_items,
        "total_amount": total_amount,
        "total_reimbursable": total_reimbursable,
        "all_items_compliant": all_compliant,
        "missing_receipts": missing_receipts,
        "requires_manager_approval": requires_approval,
        "recommendation": "approve" if all_compliant and not missing_receipts else "review",
        "summary": (
            f"{'All items compliant' if all_compliant else 'Some items exceed policy limits'}. "
            f"Total: ${total_amount:.2f}, Reimbursable: ${total_reimbursable:.2f}."
        ),
    }


# ── Tool registry ─────────────────────────────────────────────────────────────

def get_policy_agent_tools() -> list:
    """Return all policy agent tools."""
    return [
        validate_expense_policy,
        check_receipt_requirement,
        get_policy_details,
        validate_claim_summary,
    ]
