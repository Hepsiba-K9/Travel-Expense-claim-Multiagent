"""Sequential expense workflow building logic."""

from typing import Any
from schemas.workflow_state import ExpenseClaimState


def build_sequential_expense_workflow() -> Any:
    """Build the standalone sequential expense workflow app."""
    from google.adk.workflow import Workflow
    from agents.manager_approval_agent import build_manager_approval_agent
    from agents.policy_agent import build_policy_agent
    from agents.reimbursement_agent import build_reimbursement_agent
    from tools.database_agent_tools import get_database_agent_tools
    from workflows.shared import _build_claim_intake_agent

    from apps.sequential_expense_workflow.prompt import (
        POLICY_NODE_INSTRUCTION,
        REIMBURSEMENT_NODE_INSTRUCTION,
        APPROVAL_NODE_INSTRUCTION,
    )

    base_policy_agent = build_policy_agent()
    base_reimbursement_agent = build_reimbursement_agent()
    base_approval_agent = build_manager_approval_agent()
    claim_intake_agent = _build_claim_intake_agent()

    policy_node = base_policy_agent.clone(update={
        "name": "policy_node",
        "instruction": base_policy_agent.instruction + POLICY_NODE_INSTRUCTION,
    })

    reimbursement_node = base_reimbursement_agent.clone(update={
        "name": "reimbursement_node",
        "instruction": base_reimbursement_agent.instruction + REIMBURSEMENT_NODE_INSTRUCTION,
    })

    from agents.manager_approval_agent import approval_node_callback
    approval_node = base_approval_agent.clone(update={
        "name": "approval_node",
        "instruction": base_approval_agent.instruction + APPROVAL_NODE_INSTRUCTION,
        "tools": base_approval_agent.tools,
        "before_agent_callback": approval_node_callback,
    })

    return Workflow(
        name="sequential_expense_workflow",
        description="Sequential flow: policy validation, reimbursement, approval/persistence.",
        edges=[(
            "START",
            claim_intake_agent,
            policy_node,
            reimbursement_node,
            approval_node,
        )],
        state_schema=ExpenseClaimState,
    )
