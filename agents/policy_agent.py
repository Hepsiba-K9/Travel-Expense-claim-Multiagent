"""Policy Agent for validating travel expense claims against company policies."""

from typing import Any
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from config.generation import DETERMINISTIC_GENERATION_CONFIG

from prompts.policy_agent_prompts import (
    POLICY_AGENT_NAME,
    POLICY_AGENT_DESCRIPTION,
    POLICY_AGENT_INSTRUCTION,
)

DEFAULT_MODEL = settings.gemini_model


def build_policy_agent() -> Any:
    from google.adk import Agent
    from tools.policy_agent_tools import get_policy_agent_tools

    return Agent(
        name=POLICY_AGENT_NAME,
        model=DEFAULT_MODEL,
        description=POLICY_AGENT_DESCRIPTION,
        instruction=POLICY_AGENT_INSTRUCTION,
        tools=get_policy_agent_tools(),
        generate_content_config=DETERMINISTIC_GENERATION_CONFIG,
        output_key="policy_validation_result",
    )
