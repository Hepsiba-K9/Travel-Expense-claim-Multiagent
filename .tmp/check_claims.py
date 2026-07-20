"""Show all claims for EMP002 in the travel_expense database."""
import sqlite3, json, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('database/travel_expense.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("=== All claims for EMP002 ===")
cur.execute("""
    SELECT claim_id, title, trip_destination, status, total_amount, created_at, submitted_at
    FROM expense_claims
    WHERE employee_id = 'EMP002'
    ORDER BY created_at
""")
for row in cur.fetchall():
    d = dict(row)
    print(f"\n  claim_id    : {d['claim_id']}")
    print(f"  title       : {d['title']}")
    print(f"  destination : {d['trip_destination']}")
    print(f"  status      : {d['status']}")
    print(f"  total       : ${d['total_amount']}")
    print(f"  created_at  : {d['created_at']}")
    print(f"  submitted_at: {d['submitted_at']}")

print("\n=== ALL claims in DB ===")
cur.execute("""
    SELECT claim_id, employee_id, title, trip_destination, status, total_amount, created_at
    FROM expense_claims
    ORDER BY created_at
""")
for row in cur.fetchall():
    d = dict(row)
    print(f"  {d['claim_id']:35} emp={d['employee_id']} status={d['status']:12} dest={d['trip_destination']} created={d['created_at']}")

conn.close()
