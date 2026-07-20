"""Static policy detail catalog used by policy tools."""

from config.constants import MILEAGE_RATE


POLICY_DETAILS = {
    "meals": {
        "limit": "$75/day",
        "rules": ["Business purpose required", "Alcohol not reimbursable", "Receipt required over $25"],
        "per_day": True,
    },
    "transportation": {
        "limit": "$500/trip",
        "rules": ["Economy/standard class required", "Rideshare preferred over taxi", "Receipt required over $25"],
        "per_day": False,
    },
    "hotel": {
        "limit": "$250/night",
        "rules": ["Standard room only", "Receipt always required", "Only business travel dates covered"],
        "per_day": True,
    },
    "flight": {
        "limit": "$1,500/ticket",
        "rules": [
            "Economy class required",
            "Business class needs pre-approval",
            "Receipt always required",
            "Book 2 weeks in advance",
        ],
        "per_day": False,
    },
    "entertainment": {
        "limit": "$100/event",
        "rules": ["Client name required", "Business purpose required", "Receipt required over $25"],
        "per_day": False,
    },
    "miscellaneous": {
        "limit": "$50/item",
        "rules": ["Must be business-related", "Receipt required over $25", "Justification required"],
        "per_day": False,
    },
    "mileage": {
        "limit": f"${MILEAGE_RATE}/mile (IRS rate)",
        "rules": ["Personal vehicle only", "Start/end locations required", "Business purpose required"],
        "per_day": False,
    },
    "conference": {
        "limit": "$2,000/event",
        "rules": ["Prior approval required", "Registration confirmation required", "Business justification required"],
        "per_day": False,
    },
    "training": {
        "limit": "$1,000/course",
        "rules": ["Must be job-related", "Completion certificate required", "Manager approval required"],
        "per_day": False,
    },
}
