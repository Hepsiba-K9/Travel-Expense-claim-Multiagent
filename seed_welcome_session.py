"""
seed_welcome_session.py
-----------------------
Replaces (or creates) the seeded "START HERE" welcome session in the
ADK session database with a rich, comprehensive project guide.

Run from the project root:
    python seed_welcome_session.py

This script targets:
    adk_apps/travel_expense_agent/.adk/session.db
"""

import sqlite3
import json
import time
import uuid
from pathlib import Path

# ── paths ────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent

TARGETS = [
    {
        "db": ROOT / "apps" / "travel_expense_agent" / ".adk" / "session.db",
        "app_name": "travel_expense_agent"
    },
    {
        "db": ROOT / "apps" / "sequential_expense_workflow" / ".adk" / "session.db",
        "app_name": "sequential_expense_workflow"
    },
    {
        "db": ROOT / "apps" / "parallel_expense_workflow" / ".adk" / "session.db",
        "app_name": "parallel_expense_workflow"
    }
]

USER_ID    = "user"
SESSION_ID = "welcome-travel-expense-agent"   # deterministic, same as before

# ── welcome message content ───────────────────────────────────────────────────
WELCOME_TEXT = """\
# 🌍 Travel Expense Agent — Project Dashboard

Welcome to the **Travel Expense Agent** demo built with Google ADK.
This session is pre-loaded as your default dashboard — everything you need
to understand and test the system is right here.

---

## 🏢 Company: TechCorp Inc.

| Field | Value |
|---|---|
| Company | TechCorp Inc. |
| Policy Version | v2.0 (2026) |
| Currency | USD (multi-currency supported) |
| Receipt Threshold | $25.00 |
| Auto-Approval Limit | $500.00 |
| IRS Mileage Rate | $0.67 / mile |

---

## 📋 Expense Policy Limits

| Category | Limit | Type | Receipt Required Above |
|---|---|---|---|
| ✈️ Flight | $1,500.00 | Per ticket | Always |
| 🏨 Hotel | $250.00 | Per night | Always |
| 🍽️ Meals | $75.00 | Per day | $25.00 |
| 🚗 Transportation | $500.00 | Per trip | $25.00 |
| 🎤 Conference | $2,000.00 | Per event | Always |
| 📚 Training | $1,000.00 | Per course | Always |
| 🎭 Entertainment | $100.00 | Per event | $25.00 |
| 🚘 Mileage | $5,000.00 | Per trip | — |
| 📎 Miscellaneous | $50.00 | Per item | $25.00 |

**Key Rules:**
- Receipts required for any expense over **$25.00**
- Manager approval required when claim total exceeds **$500.00**
- Claims over **$1,000.00** escalate to VP-level review
- Economy class flights only (business class needs pre-approval)
- Alcohol is **never** reimbursable
- Mileage: provide start/end addresses + business purpose

---

## 💱 Supported Currencies

| Currency | Rate to USD |
|---|---|
| USD | 1.00 (base) |
| EUR | 1.08 |
| GBP | 1.27 |
| CAD | 0.74 |
| AUD | 0.65 |
| SGD | 0.74 |
| JPY | 0.0067 |
| INR | 0.012 |

---

## 👥 Sample Employees

| ID | Name | Role | Department | Manager | Expense Limit |
|---|---|---|---|---|---|
| EMP001 | Alice Johnson | Software Engineer | Engineering | Carol White (EMP003) | $1,500 |
| EMP002 | Bob Smith | Sales Representative | Sales | David Brown (EMP004) | $2,000 |
| EMP003 | Carol White | Engineering Manager | Engineering | Eve Davis (EMP005) | $5,000 |
| EMP004 | David Brown | Sales Manager | Sales | Eve Davis (EMP005) | $5,000 |
| EMP005 | Eve Davis | VP of Operations | Executive | — | $10,000 |
| EMP006 | Frank Wilson | Finance Analyst | Finance | Eve Davis (EMP005) | $1,000 |
| EMP007 | Grace Lee | HR Specialist | HR | Eve Davis (EMP005) | $1,000 |

---

## 🗂️ Sample Expense Claims

### CLM001 — NYC Conference Trip (Alice Johnson / EMP001)
| Field | Value |
|---|---|
| Destination | New York, NY |
| Dates | 2026-05-15 → 2026-05-18 |
| Status | ✅ **approved** |
| Total Submitted | $1,250.00 |
| Reimbursable | $1,200.00 |

**Line Items:**
| Category | Description | Amount | Compliant |
|---|---|---|---|
| Flight | Round trip NYC flight | $1,200.00 | ✅ |
| Hotel | Marriott NYC – 3 nights | $750.00 | ✅ |
| Meals | Business dinner Day 1 | $85.00 | ⚠️ Over $75 limit → capped |
| Meals | Lunch with team | $45.00 | ✅ |
| Transportation | Airport taxi | $65.00 | ✅ |

---

### CLM002 — Client Meeting Chicago (Bob Smith / EMP002)
| Field | Value |
|---|---|
| Destination | Chicago, IL |
| Dates | 2026-06-01 → 2026-06-03 |
| Status | 🔄 **under_review** |
| Total Submitted | $875.00 |
| Reimbursable | $850.00 |

**Line Items:**
| Category | Description | Amount | Compliant |
|---|---|---|---|
| Flight | Chicago flight | $480.00 | ✅ |
| Hotel | Hilton Chicago – 2 nights | $420.00 | ⚠️ Over $250/night limit |
| Entertainment | Client dinner | $175.00 | ⚠️ Over $100 limit → capped |
| Meals | Team lunch | $55.00 | ✅ |

---

### CLM003 — SF Team Offsite (Alice Johnson / EMP001)
| Field | Value |
|---|---|
| Destination | San Francisco, CA |
| Dates | 2026-06-10 → 2026-06-12 |
| Status | ⏳ **pending** |
| Total Submitted | $620.00 |
| Reimbursable | $600.00 |

**Line Items:**
| Category | Description | Amount | Compliant |
|---|---|---|---|
| Transportation | Rideshare to airport | $45.00 | ✅ |
| Hotel | SF Hotel – 2 nights | $520.00 | ⚠️ Over $250/night limit |
| Meals | Team dinners x2 | $130.00 | ⚠️ Over daily limit |

---

## 🤖 Available ADK Apps

### 1. `travel_expense_agent` (Main Agent)
Conversational agent with 4 specialist sub-agents:
- **orchestrator_agent** — routes your request to the right specialist
- **policy_agent** — validates expenses against company policy
- **reimbursement_agent** — calculates reimbursable amounts with currency conversion
- **manager_approval_agent** — handles approval, override, and rejection decisions

### 2. `sequential_expense_workflow`
Graph-based workflow that processes claims step by step:
```
claim_intake → policy_check → reimbursement_calc → manager_approval
```
Each node waits for the previous one to complete.

### 3. `parallel_expense_workflow`
Graph-based workflow with parallel processing:
```
claim_intake → coordinator → [policy_check ‖ reimbursement_calc] → join → manager_approval
```
Policy validation and reimbursement calculation run simultaneously, then merge before approval.

---

## 💡 Test Prompts — Try These!

### Policy Questions
```
What is the company policy for flight expenses?
What are the per diem rates for high-cost cities?
Is alcohol reimbursable?
What is the mileage reimbursement rate?
```

### Employee Lookups
```
Get employee information for EMP001.
Who is Alice Johnson's manager?
List all employees in the Engineering department.
What is the expense limit for Bob Smith?
```

### Claim Retrieval & Summary
```
Retrieve claim CLM001 and give me a full summary.
What is the status of CLM002?
Show all pending claims for EMP001.
Compare CLM001 and CLM003 side by side.
```

### Reimbursement Calculation
```
Calculate reimbursement for: hotel $420 USD for 2 nights, entertainment $175 USD, meals $85 USD.
Convert 500 EUR to USD for a flight expense.
Is a $300/night hotel in San Francisco within policy?
```

### Full Claim Processing (Main Agent)
```
Process the Chicago client meeting claim for Bob Smith (CLM002).
Submit and validate all expenses for CLM003.
Review CLM002 and decide if it should be approved or rejected.
```

### Workflow Testing
```
Run the sequential workflow for CLM002.
Process EMP002's Chicago claim in the parallel workflow.
Demonstrate the full parallel approval process for CLM001.
```

---

## 🔧 Per Diem Rates by Location

| Location Type | Rate/Day |
|---|---|
| Domestic (standard) | $59.00 |
| Domestic (high-cost) | $79.00 |
| International (standard) | $79.00 |
| International (high-cost) | $99.00 |

**High-cost cities:** New York, San Francisco, Los Angeles, Boston, Chicago, Seattle, Washington DC, Miami, London, Paris, Tokyo, Singapore, Zurich, Geneva

---

## 🗄️ Architecture Notes

| Component | Technology |
|---|---|
| Agent Framework | Google ADK (Agent Development Kit) |
| LLM | Gemini 2.5 Flash / 2.0 Flash (configurable) |
| Database | SQLite (`database/travel_expense.db`) |
| Session Store | SQLite (`.adk/session.db`) |
| Workflows | ADK Graph (sequential + parallel) |
| Config | Python + `.env` file |

---

*Start a new session and type any of the prompts above — or ask the agent anything about travel expense policies, employees, or claims!*
"""

# ── event data structure ──────────────────────────────────────────────────────
def build_welcome_event(session_id: str, ts: float) -> dict:
    return {
        "model_version": "local-seeded-guide-v2",
        "content": {
            "parts": [{"text": WELCOME_TEXT}],
            "role": "model",
        },
        "finish_reason": "STOP",
        "invocation_id": "welcome-invocation",
        "author": "orchestrator_agent",
        "actions": {
            "state_delta": {},
            "artifact_delta": {},
            "requested_auth_configs": {},
            "requested_tool_confirmations": {},
        },
        "node_info": {"path": "orchestrator_agent@welcome"},
        "id": "e1d3ccb9-bc10-4f8c-b276-bff01f717137",   # keep same ID
        "timestamp": ts,
    }


# ── constants ─────────────────────────────────────────────────────────────────
EXPENSE_DB = ROOT / "database" / "travel_expense.db"
SEED_CLAIM_IDS = {"CLM001", "CLM002", "CLM003"}


def clean_expense_db(db_path: Path) -> None:
    """Remove test-generated claims (non-seed) and reset CLM002 to under_review."""
    if not db_path.exists():
        print(f"  [SKIP] Expense DB not found: {db_path}")
        return

    conn = sqlite3.connect(str(db_path))
    cur  = conn.cursor()

    cur.execute("SELECT claim_id FROM expense_claims")
    all_ids   = [r[0] for r in cur.fetchall()]
    test_ids  = [cid for cid in all_ids if cid not in SEED_CLAIM_IDS]

    if test_ids:
        cur.execute(
            f"DELETE FROM expense_claims WHERE claim_id IN ({','.join('?' * len(test_ids))})",
            test_ids,
        )
        print(f"  [OK] Removed {len(test_ids)} test claim(s): {test_ids}")
    else:
        print("  [OK] No test claims to remove.")

    # Reset CLM002 back to under_review in case a test run changed it
    cur.execute("UPDATE expense_claims SET status='under_review' WHERE claim_id='CLM002'")
    conn.commit()
    conn.close()


# ── main ──────────────────────────────────────────────────────────────────────
def seed(db_path: Path, app_name: str) -> None:
    print(f"Seeding welcome session in: {db_path} for app: {app_name}")
    if not db_path.exists():
        print(f"  [WARN] Session DB not found: {db_path}")
        return

    conn = sqlite3.connect(str(db_path))
    cur  = conn.cursor()

    # Use a timestamp well in the future so this session sorts to the TOP
    # (ADK sorts sessions by update_time descending in the dropdown)
    now_ts = time.time() + 86_400 * 365   # ~1 year from now → always first

    session_state = json.dumps({
        "__session_metadata__": {
            "displayName": "[GUIDE] START HERE - Travel Expense Agent"
        }
    })

    event_data = json.dumps(build_welcome_event(SESSION_ID, now_ts))

    # ── upsert session ────────────────────────────────────────────────────────
    cur.execute(
        """
        INSERT INTO sessions (app_name, user_id, id, state, create_time, update_time)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(app_name, user_id, id) DO UPDATE SET
            state       = excluded.state,
            update_time = excluded.update_time
        """,
        (app_name, USER_ID, SESSION_ID, session_state, now_ts, now_ts),
    )

    # ── delete old welcome events, insert fresh one ───────────────────────────
    cur.execute(
        "DELETE FROM events WHERE session_id = ?",
        (SESSION_ID,),
    )
    cur.execute(
        """
        INSERT INTO events
            (id, app_name, user_id, session_id, invocation_id, timestamp, event_data)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "e1d3ccb9-bc10-4f8c-b276-bff01f717137",
            app_name,
            USER_ID,
            SESSION_ID,
            "welcome-invocation",
            now_ts,
            event_data,
        ),
    )

    conn.commit()
    conn.close()
    print("  [OK] Welcome session seeded successfully.")
    print(f"     Session ID  : {SESSION_ID}")
    print(f"     Display name: START HERE - Travel Expense Agent Guide")
    print(f"     Event chars : {len(WELCOME_TEXT):,}")


if __name__ == "__main__":
    print("=== Travel Expense Agent — Reset & Seed ===\n")
    print("Step 1: Clean expense DB (remove test claims)...")
    clean_expense_db(EXPENSE_DB)
    print("\nStep 2: Seed welcome session...")
    for target in TARGETS:
        seed(target["db"], target["app_name"])
    print("\nDone! Restart `adk web` if it is running.")

