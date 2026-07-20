"""Prompts for the Sequential Expense Workflow nodes."""

POLICY_NODE_INSTRUCTION = (
    "\n\nUse the normalized claim summary from claim_intake_node when the user's "
    "original prompt is short. Validate all expense items using validate_claim_summary."
)

REIMBURSEMENT_NODE_INSTRUCTION = (
    "\n\nUse the normalized claim summary from claim_intake_node when the user's "
    "original prompt is short. Calculate totals using calculate_total_reimbursement."
)

APPROVAL_NODE_INSTRUCTION = (
    "\n\nIMPORTANT: You are a ONE-TIME checkpoint. "
    "First call get_approval_context(). If it returns approval_completed=True with "
    "manager_decision/save_result, display the saved Manager Decision result and STOP. "
    "If it returns approval_completed=True without a new save_result, output "
    "'Manager has already made a decision.' and STOP. "
    "Otherwise follow your 5-step instruction exactly once."
)
