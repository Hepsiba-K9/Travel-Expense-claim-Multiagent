"""Reimbursement Calculation Agent for computing expense reimbursements."""

from typing import Any
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from config.generation import DETERMINISTIC_GENERATION_CONFIG

from prompts.reimbursement_agent_prompts import (
    REIMBURSEMENT_AGENT_NAME,
    REIMBURSEMENT_AGENT_DESCRIPTION,
    REIMBURSEMENT_AGENT_INSTRUCTION,
)

DEFAULT_MODEL = settings.gemini_model


def build_reimbursement_agent() -> Any:
    from google.adk import Agent
    from tools.reimbursement_agent_tools import get_reimbursement_agent_tools

    return Agent(
        name=REIMBURSEMENT_AGENT_NAME,
        model=DEFAULT_MODEL,
        description=REIMBURSEMENT_AGENT_DESCRIPTION,
        instruction=REIMBURSEMENT_AGENT_INSTRUCTION,
        tools=get_reimbursement_agent_tools(),
        generate_content_config=DETERMINISTIC_GENERATION_CONFIG,
        output_key="reimbursement_calculation_result",
    )
