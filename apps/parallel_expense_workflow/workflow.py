"""Parallel expense workflow building logic."""

from typing import Any
from config.generation import DETERMINISTIC_GENERATION_CONFIG
from schemas.workflow_state import ParallelWorkflowState


def build_parallel_expense_workflow() -> Any:
    """Build the standalone parallel expense workflow app."""
    from google.adk.agents import Agent
    from google.adk.workflow import JoinNode, Workflow
    from config.settings import settings
    from agents.manager_approval_agent import build_manager_approval_agent
    from agents.policy_agent import build_policy_agent
    from agents.reimbursement_agent import build_reimbursement_agent
    from tools.database_agent_tools import get_database_agent_tools
    from workflows.shared import _build_claim_intake_agent

    from apps.parallel_expense_workflow.prompt import (
        COORDINATOR_NODE_INSTRUCTION,
        POLICY_NODE_INSTRUCTION,
        REIMBURSEMENT_NODE_INSTRUCTION,
        APPROVAL_NODE_INSTRUCTION,
    )

    claim_intake_agent = _build_claim_intake_agent()

    coordinator_agent = Agent(
        name="coordinator_node",
        model=settings.gemini_model,
        description="Normalize the travel expense request before parallel work starts.",
        instruction=COORDINATOR_NODE_INSTRUCTION,
        generate_content_config=DETERMINISTIC_GENERATION_CONFIG,
        output_key="coordinator_result",
    )

    base_policy_agent = build_policy_agent()
    base_reimbursement_agent = build_reimbursement_agent()
    base_approval_agent = build_manager_approval_agent()

    policy_node = base_policy_agent.clone(update={
        "name": "policy_node",
        "instruction": base_policy_agent.instruction + POLICY_NODE_INSTRUCTION,
        "output_key": "policy_validation_result",
    })

    reimbursement_node = base_reimbursement_agent.clone(update={
        "name": "reimbursement_node",
        "instruction": base_reimbursement_agent.instruction + REIMBURSEMENT_NODE_INSTRUCTION,
        "output_key": "reimbursement_calculation_result",
    })

    from agents.manager_approval_agent import approval_node_callback
    approval_node = base_approval_agent.clone(update={
        "name": "approval_node",
        "instruction": base_approval_agent.instruction + APPROVAL_NODE_INSTRUCTION,
        "tools": base_approval_agent.tools,
        "before_agent_callback": approval_node_callback,
    })

    join_policy_reimbursement = JoinNode(
        name="join_policy_reimbursement",
        description="Wait for policy validation and reimbursement calculation to finish.",
        state_schema=ParallelWorkflowState,
    )

    return Workflow(
        name="parallel_expense_workflow",
        description="Coordinator, parallel policy/reimbursement, join, approval/persistence.",
        edges=[(
            "START",
            claim_intake_agent,
            coordinator_agent,
            (policy_node, reimbursement_node),
            join_policy_reimbursement,
            approval_node,
        )],
        max_concurrency=2,
        state_schema=ParallelWorkflowState,
    )
