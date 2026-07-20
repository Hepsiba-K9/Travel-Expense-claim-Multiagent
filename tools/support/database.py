"""Database connection helper used by agent tools.

Returns a plain sqlite3.Connection with:
  - row_factory = sqlite3.Row  (row["column"] works natively — no wrapper needed)
  - foreign_keys enforced
"""

import sqlite3
from pathlib import Path

from config.settings import settings


def get_db_connection() -> sqlite3.Connection:
    """Return a SQLite connection with dict-style column access via sqlite3.Row.

    If the database file does not exist it is initialised and seeded
    automatically via database.init_db.init_database().

    Usage:
        conn = get_db_connection()
        cur  = conn.cursor()
        cur.execute("SELECT * FROM employees WHERE employee_id = ?", (eid,))
        row  = cur.fetchone()   # sqlite3.Row → row["name"] works directly
        conn.close()
    """
    db_file = Path(settings.absolute_db_path)
    if not db_file.exists():
        from database.init_db import init_database
        init_database(str(db_file))

    conn = sqlite3.connect(str(db_file))
    conn.row_factory = sqlite3.Row          # row["column_name"] natively supported
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
