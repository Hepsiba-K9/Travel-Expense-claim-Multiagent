"""Final verification - confirm session ordering."""
import sqlite3, json, sys
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('adk_apps/travel_expense_agent/.adk/session.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("=== ADK Session Dropdown Order (update_time DESC) ===\n")
cur.execute("SELECT id, state, update_time FROM sessions ORDER BY update_time DESC")
for i, row in enumerate(cur.fetchall(), 1):
    d = dict(row)
    state = json.loads(d['state'])
    name = state.get('__session_metadata__', {}).get('displayName', 'Unnamed')
    ts = datetime.fromtimestamp(d['update_time'])
    marker = " <-- SELECTED BY DEFAULT (most recent)" if i == 1 else ""
    print(f"  #{i}  [{ts.strftime('%Y-%m-%d')}]  {name}{marker}")
    print(f"       id={d['id']}\n")

conn.close()
