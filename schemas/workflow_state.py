"""Workflow state schemas for the orchestrator."""

from typing import Any

from pydantic import BaseModel, Field


class ExpenseClaimState(BaseModel):
    """State shared across the sequential workflow."""

    employee_id: str = ""
    claim_title: str = ""
    destination: str = ""
    start_date: str = ""
    end_date: str = ""
    expense_items: list = Field(default_factory=list)

    claim_intake_result: Any = None
    policy_result: Any = None
    policy_validation_result: Any = None
    all_items_compliant: bool = True
    requires_approval: bool = False
    total_amount: float = 0.0

    reimbursement_result: Any = None
    reimbursement_calculation_result: Any = None
    reimbursable_amount: float = 0.0

    approval_decision: Any = None
    approval_comments: str = ""
    approval_completed: bool = False
    approval_timestamp: str = ""

    saved_claim_id: str = ""
    workflow_status: str = "initialized"


class ParallelWorkflowState(BaseModel):
    """State shared across the parallel workflow."""

    employee_id: str = ""
    expense_items: list = Field(default_factory=list)
    destination: str = ""

    claim_intake_result: Any = None
    coordinator_result: Any = None
    policy_validation: dict = Field(default_factory=dict)
    policy_validation_result: Any = None
    employee_info: dict = Field(default_factory=dict)
    reimbursement_calculation_result: Any = None
    approval_decision: Any = None
    approval_completed: bool = False
    approval_timestamp: str = ""

    total_amount: float = 0.0
    reimbursable_amount: float = 0.0
    is_valid: bool = True
    workflow_status: str = "initialized"
