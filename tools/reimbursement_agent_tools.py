"""Reimbursement Agent Tools — single source of truth for all expense mathematics.

Every dollar cap and currency conversion in the project must go through
calculate_reimbursement() or calculate_mileage_reimbursement().
policy_agent_tools.py calls these functions directly so the two tool files
never duplicate limit logic.
"""

import math

from config.constants import (
    CURRENCY_RATES,
    EXPENSE_LIMITS,
    HIGH_COST_CITIES,
    MILEAGE_RATE,
    PER_DIEM_RATES,
    VALID_CATEGORIES,
)


# ── Currency ──────────────────────────────────────────────────────────────────

def convert_currency_to_usd(amount: float, from_currency: str) -> dict:
    """Convert an amount from a foreign currency to USD.

    Args:
        amount: The amount to convert (must be > 0).
        from_currency: ISO currency code (e.g. EUR, GBP, INR, CAD).

    Returns:
        dict: original_amount, original_currency, exchange_rate, usd_amount,
              calculation string.
    """
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return {"status": "error", "message": "amount must be numeric."}
    if not math.isfinite(amount) or amount <= 0:
        return {"status": "error", "message": "amount must be a positive finite number."}

    currency = from_currency.upper().strip()
    if currency not in CURRENCY_RATES:
        return {
            "status": "error",
            "message": (
                f"Currency '{currency}' not supported. "
                f"Supported: {', '.join(CURRENCY_RATES.keys())}"
            ),
        }

    rate = CURRENCY_RATES[currency]
    usd = round(amount * rate, 2)
    return {
        "status": "success",
        "original_amount": round(amount, 2),
        "original_currency": currency,
        "exchange_rate": rate,
        "usd_amount": usd,
        "calculation": f"{amount:.2f} {currency} × {rate} = ${usd:.2f} USD",
    }


# ── Mileage ───────────────────────────────────────────────────────────────────

def calculate_mileage_reimbursement(miles: float, trip_description: str = "") -> dict:
    """Calculate mileage reimbursement at the current IRS standard rate.

    Args:
        miles: Business miles driven (must be > 0).
        trip_description: Optional description of the business trip.

    Returns:
        dict: miles, rate_per_mile, calculated_amount, reimbursable_amount,
              was_capped, calculation string.
    """
    try:
        miles = float(miles)
    except (TypeError, ValueError):
        return {"status": "error", "message": "miles must be numeric."}
    if not math.isfinite(miles) or miles <= 0:
        return {"status": "error", "message": "miles must be a positive finite number."}

    raw = miles * MILEAGE_RATE
    cap = EXPENSE_LIMITS.get("mileage", 5_000.0)
    reimbursable = min(raw, cap)
    capped = raw > cap

    return {
        "status": "success",
        "miles": round(miles, 1),
        "rate_per_mile": MILEAGE_RATE,
        "calculated_amount": round(raw, 2),
        "reimbursable_amount": round(reimbursable, 2),
        "was_capped": capped,
        "cap_amount": cap if capped else None,
        "trip_description": trip_description,
        "calculation": (
            f"{miles:.1f} miles × ${MILEAGE_RATE}/mile = ${raw:.2f}"
            + (f" (capped at ${cap:.2f})" if capped else "")
        ),
    }


# ── Per Diem ──────────────────────────────────────────────────────────────────

def calculate_per_diem(destination: str, num_days: int, travel_type: str = "domestic") -> dict:
    """Calculate the per diem meal-and-incidental allowance for a trip.

    Use this when the employee claims a flat per diem instead of itemised
    meal receipts.  For itemised claims use calculate_reimbursement with
    category='meals'.

    Args:
        destination: Travel destination city or country.
        num_days: Number of travel days (must be > 0).
        travel_type: 'domestic' or 'international'.

    Returns:
        dict: daily_rate, total_per_diem, is_high_cost_city, rate_category,
              calculation string.
    """
    try:
        num_days = int(num_days)
    except (TypeError, ValueError):
        return {"status": "error", "message": "num_days must be an integer."}
    if num_days <= 0:
        return {"status": "error", "message": "num_days must be positive."}

    dest_lower = destination.lower()
    is_high_cost = any(city in dest_lower for city in HIGH_COST_CITIES)

    if travel_type.lower() == "international":
        rate_key = "high_cost_international" if is_high_cost else "international_standard"
    else:
        rate_key = "high_cost_domestic" if is_high_cost else "domestic"

    daily_rate = PER_DIEM_RATES.get(rate_key, PER_DIEM_RATES["default"])
    total = round(daily_rate * num_days, 2)

    return {
        "status": "success",
        "destination": destination,
        "num_days": num_days,
        "travel_type": travel_type,
        "is_high_cost_city": is_high_cost,
        "daily_rate": daily_rate,
        "total_per_diem": total,
        "rate_category": rate_key,
        "calculation": f"{num_days} days × ${daily_rate:.2f}/day = ${total:.2f}",
    }


# ── Single-item reimbursement (cap source of truth) ───────────────────────────

def calculate_reimbursement(
    category: str,
    amount: float,
    currency: str = "USD",
    num_days: int = 1,
    miles: float = 0.0,
) -> dict:
    """Calculate the reimbursable amount for ONE expense item.

    This is the authoritative cap function.  policy_agent_tools.validate_expense_policy
    calls this function for its cap mathematics so the limit is never duplicated.

    For mileage, pass the miles driven in the ``miles`` argument; ``amount`` is
    ignored for mileage.  For every other category, pass the spend amount in
    ``amount`` and the currency in ``currency``.

    Args:
        category:  Expense category (meals, hotel, flight, transportation, …).
        amount:    Spend amount in the given currency (not used for mileage).
        currency:  ISO currency code, default USD.
        num_days:  Trip duration — applies the per-day limit for meals and hotel.
        miles:     Business miles driven — required when category is 'mileage'.

    Returns:
        dict: amount_usd, policy_limit, reimbursable_amount, deduction,
              calculation string, and optional currency_conversion note.
    """
    category = category.lower().strip()

    if category not in VALID_CATEGORIES:
        return {
            "status": "error",
            "message": (
                f"Invalid category '{category}'. "
                f"Valid categories: {', '.join(VALID_CATEGORIES)}"
            ),
        }

    # ── Mileage: delegate entirely to its own calculator ─────────────────────
    if category == "mileage":
        if miles <= 0:
            return {
                "status": "error",
                "message": (
                    "For mileage expenses pass the business miles driven in the 'miles' "
                    "argument.  The 'amount' argument is not used for mileage."
                ),
            }
        return calculate_mileage_reimbursement(miles)

    # ── All other categories ──────────────────────────────────────────────────
    try:
        amount = float(amount)
        num_days = int(num_days)
    except (TypeError, ValueError):
        return {"status": "error", "message": "amount and num_days must be numeric."}

    if not math.isfinite(amount) or amount <= 0:
        return {"status": "error", "message": "amount must be a positive finite number."}
    if num_days <= 0:
        return {"status": "error", "message": "num_days must be positive."}

    currency = currency.upper().strip()
    if currency not in CURRENCY_RATES:
        return {
            "status": "error",
            "message": (
                f"Currency '{currency}' not supported. "
                f"Supported: {', '.join(CURRENCY_RATES.keys())}"
            ),
        }

    # Currency conversion
    amount_usd = round(amount * CURRENCY_RATES[currency], 4)
    conversion_note = (
        f"{amount:.2f} {currency} × {CURRENCY_RATES[currency]} = ${amount_usd:.2f} USD"
        if currency != "USD"
        else None
    )

    # Per-day limits for meals and hotel; flat limit for everything else
    limit = EXPENSE_LIMITS[category]
    total_limit = round(limit * num_days, 2) if category in ("meals", "hotel") else limit

    reimbursable = round(min(amount_usd, total_limit), 2)
    deduction = round(max(0.0, amount_usd - reimbursable), 2)
    amount_usd = round(amount_usd, 2)

    return {
        "status": "success",
        "category": category,
        "original_amount": round(amount, 2),
        "original_currency": currency,
        "amount_usd": amount_usd,
        "policy_limit": total_limit,
        "reimbursable_amount": reimbursable,
        "deduction": deduction,
        "num_days": num_days,
        "currency_conversion": conversion_note,
        "calculation": f"min(${amount_usd:.2f}, ${total_limit:.2f} limit) = ${reimbursable:.2f}",
    }


# ── Multi-item reimbursement ──────────────────────────────────────────────────

def calculate_total_reimbursement(expense_items: list) -> dict:
    """Calculate total reimbursement for a list of expense items.

    Calls calculate_reimbursement() per item — all cap logic stays in one place.

    Each item dict should contain:
        category    (required)
        amount      (required for non-mileage)
        currency    (optional, default USD)
        num_days    (optional, default 1)
        miles       (required for mileage category)
        description (optional, used in output only)

    Args:
        expense_items: List of expense item dicts.

    Returns:
        dict: per-item breakdowns, category subtotals, grand totals, and
              an overall summary string.
    """
    if not expense_items:
        return {"status": "error", "message": "No expense items provided."}

    item_calculations: list = []
    category_totals: dict = {}
    grand_submitted = 0.0
    grand_reimbursable = 0.0

    for i, item in enumerate(expense_items, start=1):
        category = str(item.get("category", "")).lower().strip()
        amount = item.get("amount", 0)
        currency = item.get("currency", "USD")
        num_days = item.get("num_days", 1)
        miles = item.get("miles", 0.0)
        description = item.get("description", f"Item {i}")

        calc = calculate_reimbursement(category, amount, currency, num_days, miles)

        if calc["status"] == "success":
            submitted = calc.get("amount_usd", float(amount))
            reimb = calc.get("reimbursable_amount", 0.0)

            grand_submitted += submitted
            grand_reimbursable += reimb

            cat = category_totals.setdefault(
                category, {"submitted": 0.0, "reimbursable": 0.0, "count": 0}
            )
            cat["submitted"] = round(cat["submitted"] + submitted, 2)
            cat["reimbursable"] = round(cat["reimbursable"] + reimb, 2)
            cat["count"] += 1

            item_calculations.append({
                "item_index": i,
                "description": description,
                "category": category,
                "submitted_usd": round(submitted, 2),
                "reimbursable_usd": round(reimb, 2),
                "deduction": round(submitted - reimb, 2),
                "calculation": calc.get("calculation", ""),
            })
        else:
            item_calculations.append({
                "item_index": i,
                "description": description,
                "category": category,
                "error": calc.get("message", "Calculation error"),
            })

    has_errors = any("error" in item for item in item_calculations)
    grand_submitted = round(grand_submitted, 2)
    grand_reimbursable = round(grand_reimbursable, 2)
    deductions = round(grand_submitted - grand_reimbursable, 2)
    rate = round(grand_reimbursable / grand_submitted * 100, 1) if grand_submitted > 0 else 0.0

    return {
        "status": "partial_error" if has_errors else "success",
        "item_calculations": item_calculations,
        "category_totals": category_totals,
        "grand_total_submitted_usd": grand_submitted,
        "grand_total_reimbursable_usd": grand_reimbursable,
        "total_deductions": deductions,
        "reimbursement_rate": rate,
        "summary": (
            f"Submitted: ${grand_submitted:.2f} | "
            f"Reimbursable: ${grand_reimbursable:.2f} | "
            f"Deductions: ${deductions:.2f}"
        ),
    }


# ── Tool registry ─────────────────────────────────────────────────────────────

def get_reimbursement_agent_tools() -> list:
    """Return all reimbursement agent tools."""
    return [
        calculate_reimbursement,
        calculate_total_reimbursement,
    ]
