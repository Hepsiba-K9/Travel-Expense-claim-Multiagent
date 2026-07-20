"""Prompts for the Parallel Expense Workflow nodes."""

COORDINATOR_NODE_INSTRUCTION = (
    "Read the normalized claim summary from claim_intake_node. Summarize the "
    "employee ID, employee name, claim ID if present, trip details, dates, and expense items. "
    "Do not validate, calculate, approve, or save; prepare the request for the "
    "policy and reimbursement nodes."
)

POLICY_NODE_INSTRUCTION = (
    "\n\nUse the normalized claim summary from claim_intake_node/coordinator_node. "
    "Validate all expense items using validate_claim_summary."
)

REIMBURSEMENT_NODE_INSTRUCTION = (
    "\n\nUse the normalized claim summary from claim_intake_node/coordinator_node. "
    "Calculate final reimbursement using calculate_total_reimbursement."
)

APPROVAL_NODE_INSTRUCTION = (
    "\n\nIMPORTANT: You are a ONE-TIME checkpoint. "
    "First call get_approval_context(). If it returns approval_completed=True with "
    "manager_decision/save_result, display the saved Manager Decision result and STOP. "
    "If it returns approval_completed=True without a new save_result, output "
    "'Manager has already made a decision.' and STOP. "
    "Otherwise follow your 5-step instruction exactly once."
)
