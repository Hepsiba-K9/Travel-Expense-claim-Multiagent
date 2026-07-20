"""Root orchestrator for travel expense management."""

from typing import Any
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from config.generation import DETERMINISTIC_GENERATION_CONFIG
from prompts.orchestrator_agent_prompts import (
    ORCHESTRATOR_AGENT_DESCRIPTION,
    ORCHESTRATOR_AGENT_INSTRUCTION,
    ORCHESTRATOR_AGENT_NAME,
)

DEFAULT_MODEL = settings.gemini_model


def build_orchestrator_agent() -> Any:
    """Build the root/start agent with specialist agents and database tools."""
    from google.adk.agents import Agent
    from agents.manager_approval_agent import build_manager_approval_agent
    from agents.policy_agent import build_policy_agent
    from agents.reimbursement_agent import build_reimbursement_agent
    from tools.database_agent_tools import get_database_agent_tools

    policy_agent = build_policy_agent()
    reimbursement_agent = build_reimbursement_agent()
    manager_approval_agent = build_manager_approval_agent()

    return Agent(
        name=ORCHESTRATOR_AGENT_NAME,
        model=DEFAULT_MODEL,
        instruction=ORCHESTRATOR_AGENT_INSTRUCTION,
        tools=get_database_agent_tools(),
        generate_content_config=DETERMINISTIC_GENERATION_CONFIG,
        sub_agents=[
            policy_agent,
            reimbursement_agent,
            manager_approval_agent,
        ],
        description=ORCHESTRATOR_AGENT_DESCRIPTION,
    )


root_agent = build_orchestrator_agent()
