"""SQLite database initialization script for Travel Expense Agent."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings

def execute_sql_script(conn, script_path: Path):
    """Execute a SQL script statement-by-statement."""
    with open(script_path, "r", encoding="utf-8") as f:
        sql_content = f.read()

    # Split statements by semi-colon followed by a newline
    # This prevents splitting semi-colons inside text values if formatted correctly
    statements = sql_content.replace("\r\n", "\n").split(";\n")
    
    with conn.cursor() as cursor:
        for statement in statements:
            statement = statement.strip()
            if not statement or statement.startswith("--"):
                continue
            try:
                cursor.execute(statement)
            except Exception as e:
                print(f"Error executing statement:\n{statement}\nError: {e}")
                raise e
    conn.commit()

def init_database(db_path: str = None) -> str:
    """Initialize the SQLite database with schema and seed data.
    
    Returns:
        The SQLite database path.
    """
    schema_path = Path(__file__).parent / "schema.sql"
    seed_path = Path(__file__).parent / "seed_data.sql"

    import sqlite3
    if db_path is None:
        db_path = settings.absolute_db_path

    db_dir = Path(db_path).parent
    db_dir.mkdir(parents=True, exist_ok=True)

    print(f"Initializing SQLite database at: {db_path}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON")

    # Load and execute schema
    print("Creating SQLite tables...")
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    conn.executescript(schema_sql)

    # Load and execute seed data
    print("Inserting SQLite seed data...")
    with open(seed_path, "r", encoding="utf-8") as f:
        seed_sql = f.read()
    conn.executescript(seed_sql)

    conn.commit()

    # Verify tables created
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"SQLite Tables created: {tables}")

    cursor.execute("SELECT COUNT(*) FROM employees")
    emp_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM expense_claims")
    claim_count = cursor.fetchone()[0]
    print(f"Seeded {emp_count} employees and {claim_count} expense claims.")

    conn.close()
    print("SQLite database initialized successfully!")
    return db_path

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Initialize the Travel Expense Agent database")
    parser.add_argument("--db-path", type=str, help="Path to the SQLite database file", default=None)
    args = parser.parse_args()
    init_database(args.db_path)
