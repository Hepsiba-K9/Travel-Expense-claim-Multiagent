"""Constants for Travel Expense Agent."""

# Expense category limits (in USD)
EXPENSE_LIMITS = {
    "meals": 75.00,          # Per day
    "transportation": 500.00, # Per trip
    "hotel": 250.00,          # Per night
    "flight": 1500.00,        # Per ticket
    "entertainment": 100.00,  # Per event
    "miscellaneous": 50.00,   # Per item
    "mileage": 5000.00,       # Per trip (computed)
    "conference": 2000.00,    # Per event
    "training": 1000.00,      # Per course
}

# Currency conversion rates to USD
CURRENCY_RATES = {
    "USD": 1.0,
    "EUR": 1.08,
    "GBP": 1.27,
    "INR": 0.012,
    "CAD": 0.74,
    "AUD": 0.65,
    "JPY": 0.0067,
    "SGD": 0.74,
}

# IRS standard mileage rate (USD per mile)
MILEAGE_RATE = 0.67

# Per diem rates by destination (USD per day)
PER_DIEM_RATES = {
    "domestic": 59.00,
    "international_standard": 79.00,
    "high_cost_domestic": 79.00,
    "high_cost_international": 99.00,
    "default": 59.00,
}

# Cities with higher per diem rates
HIGH_COST_CITIES = [
    "new york", "san francisco", "los angeles", "boston", "chicago",
    "seattle", "washington dc", "miami", "london", "paris",
    "tokyo", "singapore", "zurich", "geneva",
]

# Receipt required above this amount
RECEIPT_THRESHOLD = 25.00

# Manager approval required above this total amount
APPROVAL_REQUIRED_THRESHOLD = 500.00

# Expense statuses
STATUS_PENDING = "pending"
STATUS_APPROVED = "approved"
STATUS_REJECTED = "rejected"
STATUS_SUBMITTED = "submitted"
STATUS_UNDER_REVIEW = "under_review"

# Valid expense categories
VALID_CATEGORIES = list(EXPENSE_LIMITS.keys())
