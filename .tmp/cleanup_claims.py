"""
Clean up test-generated claims from the travel_expense database.
Keeps only the 3 seeded claims: CLM001, CLM002, CLM003.
"""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

SEED_CLAIMS = {'CLM001', 'CLM002', 'CLM003'}
DB = 'database/travel_expense.db'

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Find all non-seed claims
cur.execute("SELECT claim_id, employee_id, title, status, created_at FROM expense_claims ORDER BY created_at")
all_claims = cur.fetchall()

print("Current claims:")
for row in all_claims:
    d = dict(row)
    tag = "[SEED]" if d['claim_id'] in SEED_CLAIMS else "[TEST]"
    print(f"  {tag} {d['claim_id']:30} emp={d['employee_id']} status={d['status']:12} created={d['created_at']}")

test_ids = [dict(r)['claim_id'] for r in all_claims if dict(r)['claim_id'] not in SEED_CLAIMS]

if test_ids:
    print(f"\nDeleting {len(test_ids)} test claim(s): {test_ids}")
    cur.execute(
        f"DELETE FROM expense_claims WHERE claim_id IN ({','.join('?' for _ in test_ids)})",
        test_ids
    )
    # Also reset CLM002 status back to under_review (it might have been changed by tests)
    cur.execute(
        "UPDATE expense_claims SET status='under_review' WHERE claim_id='CLM002'",
    )
    conn.commit()
    print("Done. Remaining claims:")
    cur.execute("SELECT claim_id, employee_id, title, status FROM expense_claims ORDER BY claim_id")
    for row in cur.fetchall():
        print(f"  {dict(row)}")
else:
    print("\nNo test claims to delete.")

conn.close()
