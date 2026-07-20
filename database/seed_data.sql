-- Seed data for Travel Expense Agent SQLite database

INSERT OR IGNORE INTO employees (employee_id, name, email, department, role, manager_id, expense_limit) VALUES
    ('EMP001', 'Alice Johnson', 'alice.johnson@company.com', 'Engineering', 'Software Engineer', 'EMP003', 1500.00),
    ('EMP002', 'Bob Smith', 'bob.smith@company.com', 'Sales', 'Sales Representative', 'EMP004', 2000.00),
    ('EMP003', 'Carol White', 'carol.white@company.com', 'Engineering', 'Engineering Manager', 'EMP005', 5000.00),
    ('EMP004', 'David Brown', 'david.brown@company.com', 'Sales', 'Sales Manager', 'EMP005', 5000.00),
    ('EMP005', 'Eve Davis', 'eve.davis@company.com', 'Executive', 'VP of Operations', NULL, 10000.00),
    ('EMP006', 'Frank Wilson', 'frank.wilson@company.com', 'Finance', 'Finance Analyst', 'EMP005', 1000.00),
    ('EMP007', 'Grace Lee', 'grace.lee@company.com', 'HR', 'HR Specialist', 'EMP005', 1000.00);

INSERT OR IGNORE INTO expense_categories (category_name, daily_limit, per_item_limit, requires_receipt_above, requires_approval_above, description) VALUES
    ('meals', 75.00, NULL, 25.00, 500.00, 'Business meals and dining expenses'),
    ('transportation', NULL, 500.00, 25.00, 500.00, 'Ground transportation including taxis, rideshare, public transit'),
    ('hotel', 250.00, NULL, 0.00, 500.00, 'Hotel and accommodation expenses'),
    ('flight', NULL, 1500.00, 0.00, 500.00, 'Airfare and flight-related expenses'),
    ('entertainment', NULL, 100.00, 25.00, 500.00, 'Client entertainment and team events'),
    ('miscellaneous', NULL, 50.00, 25.00, 500.00, 'Other business-related expenses'),
    ('mileage', NULL, 5000.00, 0.00, 500.00, 'Personal vehicle mileage reimbursement'),
    ('conference', NULL, 2000.00, 0.00, 500.00, 'Conference registration and related expenses'),
    ('training', NULL, 1000.00, 0.00, 500.00, 'Professional training and certification expenses');

INSERT OR IGNORE INTO expense_claims (claim_id, employee_id, title, description, trip_destination, trip_start_date, trip_end_date, total_amount, reimbursable_amount, currency, status, submitted_at) VALUES
    ('CLM001', 'EMP001', 'NYC Conference Trip', 'Annual tech conference in New York City', 'New York, NY', '2026-05-15', '2026-05-18', 1250.00, 1200.00, 'USD', 'approved', '2026-05-20 10:00:00'),
    ('CLM002', 'EMP002', 'Client Meeting - Chicago', 'Client meetings and entertainment', 'Chicago, IL', '2026-06-01', '2026-06-03', 875.00, 850.00, 'USD', 'under_review', '2026-06-05 09:30:00'),
    ('CLM003', 'EMP001', 'SF Team Offsite', 'Engineering team quarterly offsite', 'San Francisco, CA', '2026-06-10', '2026-06-12', 620.00, 600.00, 'USD', 'pending', NULL);

INSERT OR IGNORE INTO expense_items (claim_id, category, description, amount, currency, amount_usd, expense_date, receipt_attached, is_policy_compliant, reimbursable_amount) VALUES
    ('CLM001', 'flight', 'Round trip NYC flight', 1200.00, 'USD', 1200.00, '2026-05-15', 1, 1, 1200.00),
    ('CLM001', 'hotel', 'Marriott NYC - 3 nights', 750.00, 'USD', 750.00, '2026-05-15', 1, 1, 750.00),
    ('CLM001', 'meals', 'Business dinner - Day 1', 85.00, 'USD', 85.00, '2026-05-15', 1, 0, 75.00),
    ('CLM001', 'meals', 'Lunch with team', 45.00, 'USD', 45.00, '2026-05-16', 1, 1, 45.00),
    ('CLM001', 'transportation', 'Airport taxi', 65.00, 'USD', 65.00, '2026-05-15', 1, 1, 65.00),
    ('CLM002', 'flight', 'Chicago flight', 480.00, 'USD', 480.00, '2026-06-01', 1, 1, 480.00),
    ('CLM002', 'hotel', 'Hilton Chicago - 2 nights', 420.00, 'USD', 420.00, '2026-06-01', 1, 0, 400.00),
    ('CLM002', 'entertainment', 'Client dinner', 175.00, 'USD', 175.00, '2026-06-01', 1, 0, 100.00),
    ('CLM002', 'meals', 'Team lunch', 55.00, 'USD', 55.00, '2026-06-02', 1, 1, 55.00),
    ('CLM003', 'transportation', 'Rideshare to airport', 45.00, 'USD', 45.00, '2026-06-10', 1, 1, 45.00),
    ('CLM003', 'hotel', 'SF Hotel - 2 nights', 520.00, 'USD', 520.00, '2026-06-10', 1, 0, 500.00),
    ('CLM003', 'meals', 'Team dinners x2', 130.00, 'USD', 130.00, '2026-06-10', 1, 0, 150.00);

INSERT OR IGNORE INTO approval_history (claim_id, action, actor_id, actor_name, comments) VALUES
    ('CLM001', 'submitted', 'EMP001', 'Alice Johnson', 'Submitting NYC conference expenses for reimbursement'),
    ('CLM001', 'reviewed', 'EMP003', 'Carol White', 'Reviewed all receipts. One meal exceeded limit.'),
    ('CLM001', 'approved', 'EMP003', 'Carol White', 'Approved with meal adjustment. Total: $1,200'),
    ('CLM002', 'submitted', 'EMP002', 'Bob Smith', 'Client meeting expenses - Chicago trip'),
    ('CLM002', 'reviewed', 'EMP004', 'David Brown', 'Under review - hotel and entertainment need clarification');
