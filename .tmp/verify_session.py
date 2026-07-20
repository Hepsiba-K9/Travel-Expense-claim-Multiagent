"""Verify the seeded welcome session."""
import sqlite3
import json

conn = sqlite3.connect("adk_apps/travel_expense_agent/.adk/session.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("=== Sessions (sorted by update_time DESC) ===")
cur.execute("SELECT id, state, create_time, update_time FROM sessions ORDER BY update_time DESC")
for row in cur.fetchall():
    d = dict(row)
    state = json.loads(d['state']) if d['state'] else {}
    meta = state.get('__session_metadata__', {})
    print(f"  [{d['update_time']:.0f}] {meta.get('displayName','?')}")
    print(f"         id={d['id']}")

print("\n=== Welcome event preview (first 500 chars) ===")
cur.execute("SELECT event_data FROM events WHERE session_id = 'welcome-travel-expense-agent'")
row = cur.fetchone()
if row:
    ev = json.loads(row['event_data'])
    text = ev['content']['parts'][0]['text']
    print(text[:500])
    print(f"\n... total: {len(text)} chars")
else:
    print("  NO welcome event found!")

conn.close()
