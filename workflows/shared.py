"""Shared nodes for workflows."""

from typing import Any
from config.generation import DETERMINISTIC_GENERATION_CONFIG

CLAIM_INTAKE_INSTRUCTION = """
You are the claim intake node. Users may give short requests such as:
- process EMP002 Chicago claim
- run the parallel workflow for CLM002
- check Bob's latest travel expense

Normalize the request before downstream processing.

Steps:
1. Extract any employee ID, claim ID, destination, trip title, dates, and expense items
   from the user message.
2. If a claim ID is present (e.g. "CLM002"), call get_expense_claim with that ID directly.
3. If an employee ID is present but no claim ID, call get_claims_for_employee and
   AUTO-SELECT the single best match using this priority:
     a) Exact claim ID match.
     b) Single claim whose trip_destination or title contains the user's keyword
        (e.g. "Chicago" → pick the claim with Chicago in its destination/title).
     c) If still ambiguous, pick the claim with the lowest/oldest claim_id (i.e. the
        canonical seeded claim) — do NOT ask the user to choose.
4. NEVER use adk_request_input to ask the user which claim to use. Always resolve it
   yourself using the rules above.
5. If employee details are needed, call get_employee_info.
6. If the user provides expense items directly, use those items.
7. Only ask a follow-up question if both the employee ID and destination/title are
   completely missing from the request.

Return a normalized claim summary containing employee_id, claim_id, title, destination,
dates, expense_items with category/amount/currency/receipt status, and the requested
workflow action. Do not validate policy, calculate reimbursement, approve, or save.

CRITICAL: NEVER output raw JSON to the user. When you retrieve the claim details,
format them beautifully as a readable summary list (e.g. bold fields for Employee, Claim ID,
Destination, Dates, and a clear bulleted list of Expenses).
"""

def _build_claim_intake_agent() -> Any:
    """Build a reusable intake node for short or incomplete user prompts."""
    from google.adk.agents import Agent
    from config.settings import settings
    from tools.database_agent_tools import (
        get_claims_for_employee,
        get_employee_info,
        get_expense_claim,
    )
    from tools.support.human_input import get_human_input_tools

    return Agent(
        name="claim_intake_node",
        model=settings.gemini_model,
        description="Extracts or retrieves claim details from short user requests.",
        instruction=CLAIM_INTAKE_INSTRUCTION,
        tools=[
            get_employee_info,
            get_expense_claim,
            get_claims_for_employee,
        ],
        generate_content_config=DETERMINISTIC_GENERATION_CONFIG,
        output_key="claim_intake_result",
    )
