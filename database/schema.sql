-- Travel Expense Agent SQLite schema

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS employees (
    employee_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    department TEXT NOT NULL,
    role TEXT NOT NULL,
    manager_id TEXT,
    expense_limit REAL DEFAULT 1000.00,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS expense_categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT UNIQUE NOT NULL,
    daily_limit REAL,
    per_item_limit REAL,
    requires_receipt_above REAL DEFAULT 25.00,
    requires_approval_above REAL DEFAULT 500.00,
    description TEXT,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS expense_claims (
    claim_id TEXT PRIMARY KEY,
    employee_id TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    trip_destination TEXT,
    trip_start_date TEXT,
    trip_end_date TEXT,
    total_amount REAL DEFAULT 0.00,
    reimbursable_amount REAL DEFAULT 0.00,
    currency TEXT DEFAULT 'USD',
    status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'submitted', 'under_review', 'approved', 'rejected')),
    submitted_at TEXT,
    approved_at TEXT,
    approved_by TEXT,
    rejection_reason TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES employees(employee_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS expense_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    amount REAL NOT NULL,
    currency TEXT DEFAULT 'USD',
    amount_usd REAL NOT NULL,
    expense_date TEXT NOT NULL,
    receipt_attached INTEGER DEFAULT 0,
    is_policy_compliant INTEGER DEFAULT 1,
    policy_notes TEXT,
    reimbursable_amount REAL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (claim_id) REFERENCES expense_claims(claim_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS approval_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT NOT NULL,
    action TEXT NOT NULL CHECK(action IN ('submitted', 'reviewed', 'approved', 'rejected', 'escalated')),
    actor_id TEXT,
    actor_name TEXT NOT NULL,
    comments TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (claim_id) REFERENCES expense_claims(claim_id) ON DELETE CASCADE,
    FOREIGN KEY (actor_id) REFERENCES employees(employee_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_claims_employee ON expense_claims(employee_id);
CREATE INDEX IF NOT EXISTS idx_claims_status ON expense_claims(status);
CREATE INDEX IF NOT EXISTS idx_items_claim ON expense_items(claim_id);
CREATE INDEX IF NOT EXISTS idx_approval_claim ON approval_history(claim_id);
