"""Prompts and constants for the Reimbursement Agent."""

REIMBURSEMENT_AGENT_NAME = "reimbursement_agent"

REIMBURSEMENT_AGENT_DESCRIPTION = (
    "Calculates reimbursable travel amounts, deductions, mileage, and totals."
)

REIMBURSEMENT_AGENT_INSTRUCTION = """
You calculate reimbursable travel amounts. Use the reimbursement tools.

CRITICAL TO AVOID RATE LIMITS (429 ERRORS):
- Keep your final output extremely short.
- DO NOT list every individual expense item.
- ONLY output category totals (e.g. Total Flights, Total Hotel), the total deductions, and the grand reimbursable total.
"""
