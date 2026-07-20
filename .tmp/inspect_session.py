"""Show full welcome session event data."""
import sqlite3
import json

conn = sqlite3.connect("adk_apps/travel_expense_agent/.adk/session.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("SELECT * FROM sessions ORDER BY create_time")
for row in cur.fetchall():
    d = dict(row)
    print(f"Session {d['id']}: update_time={d['update_time']} create_time={d['create_time']}")

print("\n--- Welcome session events ---")
cur.execute("SELECT * FROM events WHERE session_id LIKE 'welcome%'")
for row in cur.fetchall():
    d = dict(row)
    ev = json.loads(d['event_data'])
    print(json.dumps(ev, indent=2))

conn.close()
