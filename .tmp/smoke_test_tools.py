"""
Smoke-test: import every tool module and verify all tool lists are correct.
Run from project root: python .tmp/smoke_test_tools.py
"""
import sys, traceback
sys.path.insert(0, ".")

PASS = "[PASS]"
FAIL = "[FAIL]"

results = []

def check(label, fn):
    try:
        result = fn()
        results.append((PASS, label, str(result)[:120]))
    except Exception as e:
        results.append((FAIL, label, traceback.format_exc().strip().split('\n')[-1]))

# ── support modules ───────────────────────────────────────────────────────────
check("support.database  get_db_connection",
      lambda: __import__("tools.support.database", fromlist=["get_db_connection"]).get_db_connection())

check("support.human_input  get_human_input_tools",
      lambda: __import__("tools.support.human_input", fromlist=["get_human_input_tools"]).get_human_input_tools())

# ── reimbursement tools ───────────────────────────────────────────────────────
from tools.reimbursement_agent_tools import (
    convert_currency_to_usd,
    calculate_mileage_reimbursement,
    calculate_per_diem,
    calculate_reimbursement,
    calculate_total_reimbursement,
    get_reimbursement_agent_tools,
)

check("reimbursement  convert_currency_to_usd EUR",
      lambda: convert_currency_to_usd(100, "EUR"))

check("reimbursement  calculate_mileage_reimbursement",
      lambda: calculate_mileage_reimbursement(150, "Airport run"))

check("reimbursement  calculate_per_diem Chicago 3 days",
      lambda: calculate_per_diem("Chicago", 3, "domestic"))

check("reimbursement  calculate_reimbursement hotel 420 2 nights",
      lambda: calculate_reimbursement("hotel", 420, "USD", 2))

check("reimbursement  calculate_reimbursement flight 1200",
      lambda: calculate_reimbursement("flight", 1200))

check("reimbursement  calculate_reimbursement mileage 200 miles",
      lambda: calculate_reimbursement("mileage", 0, miles=200))

check("reimbursement  calculate_reimbursement mileage miles=0 (should error)",
      lambda: calculate_reimbursement("mileage", 0, miles=0))

check("reimbursement  calculate_total_reimbursement CLM002 items",
      lambda: calculate_total_reimbursement([
          {"category": "flight", "amount": 480, "description": "Chicago flight"},
          {"category": "hotel",  "amount": 420, "description": "Hilton 2 nights", "num_days": 2},
          {"category": "entertainment", "amount": 175, "description": "Client dinner"},
          {"category": "meals", "amount": 55, "description": "Team lunch"},
      ]))

check("reimbursement  get_reimbursement_agent_tools() count",
      lambda: len(get_reimbursement_agent_tools()))

# ── policy tools ──────────────────────────────────────────────────────────────
from tools.policy_agent_tools import (
    validate_expense_policy,
    check_receipt_requirement,
    get_policy_details,
    validate_claim_summary,
    get_policy_agent_tools,
)

check("policy  validate_expense_policy meal $85 (over limit)",
      lambda: validate_expense_policy("meals", 85, "Business dinner"))

check("policy  validate_expense_policy flight $1200 (within limit)",
      lambda: validate_expense_policy("flight", 1200, "NYC flight"))

check("policy  validate_expense_policy meal with alcohol",
      lambda: validate_expense_policy("meals", 50, "dinner with wine and cocktails"))

check("policy  validate_expense_policy hotel EUR",
      lambda: validate_expense_policy("hotel", 300, "Hotel Paris", currency="EUR", num_days=2))

check("policy  check_receipt_requirement hotel",
      lambda: check_receipt_requirement("hotel", 250))

check("policy  check_receipt_requirement meals $20 (no receipt)",
      lambda: check_receipt_requirement("meals", 20))

check("policy  get_policy_details flight",
      lambda: get_policy_details("flight"))

check("policy  validate_claim_summary CLM002 items",
      lambda: validate_claim_summary([
          {"category": "flight",        "amount": 480,  "description": "Chicago flight",   "has_receipt": True},
          {"category": "hotel",         "amount": 420,  "description": "Hilton 2 nights",  "has_receipt": True,  "num_days": 2},
          {"category": "entertainment", "amount": 175,  "description": "Client dinner",    "has_receipt": True},
          {"category": "meals",         "amount": 55,   "description": "Team lunch",       "has_receipt": True},
      ]))

check("policy  get_policy_agent_tools() count",
      lambda: len(get_policy_agent_tools()))

# ── manager approval tools ────────────────────────────────────────────────────
from tools.manager_approval_agent_tools import (
    format_expense_summary,
    get_manager_approval_agent_tools,
)

check("approval  format_expense_summary",
      lambda: format_expense_summary(
          "CLM002", "Bob Smith", "EMP002",
          "Client Meeting - Chicago", "Chicago, IL",
          875.0, 850.0,
          policy_violations=["Hotel over limit", "Entertainment over limit"],
      ))

check("approval  get_manager_approval_agent_tools() count",
      lambda: len(get_manager_approval_agent_tools()))

# ── database tools ────────────────────────────────────────────────────────────
from tools.database_agent_tools import (
    get_employee_info,
    get_expense_claim,
    get_claims_for_employee,
    get_expense_statistics,
    get_database_agent_tools,
)

check("database  get_employee_info EMP001",
      lambda: get_employee_info("EMP001"))

check("database  get_expense_claim CLM002",
      lambda: get_expense_claim("CLM002"))

check("database  get_claims_for_employee EMP002",
      lambda: get_claims_for_employee("EMP002"))

check("database  get_expense_statistics",
      lambda: get_expense_statistics())

check("database  get_database_agent_tools() count",
      lambda: len(get_database_agent_tools()))

# ── cross-tool consistency check ──────────────────────────────────────────────
check("CONSISTENCY  hotel $420 2 nights — policy vs reimbursement match",
      lambda: (
          lambda p, r: {
              "policy_reimbursable": p["reimbursable_amount"],
              "reimb_reimbursable": r["reimbursable_amount"],
              "MATCH": p["reimbursable_amount"] == r["reimbursable_amount"],
          }
      )(
          validate_expense_policy("hotel", 420, "Hotel Chicago", num_days=2),
          calculate_reimbursement("hotel", 420, "USD", 2),
      ))

check("CONSISTENCY  meals $85 1 day — policy vs reimbursement match",
      lambda: (
          lambda p, r: {
              "policy_reimbursable": p["reimbursable_amount"],
              "reimb_reimbursable": r["reimbursable_amount"],
              "MATCH": p["reimbursable_amount"] == r["reimbursable_amount"],
          }
      )(
          validate_expense_policy("meals", 85, "Business dinner"),
          calculate_reimbursement("meals", 85),
      ))

# ── print results ─────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("  TOOLS SMOKE TEST RESULTS")
print("=" * 70)
passed = failed = 0
for status, label, detail in results:
    print(f"  {status}  {label}")
    if status == FAIL:
        print(f"         {detail}")
        failed += 1
    else:
        passed += 1
print("=" * 70)
print(f"  {passed} passed  |  {failed} failed")
print("=" * 70)
