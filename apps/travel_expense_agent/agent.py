"""Travel expense router app."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agents.orchestrator_agent import root_agent
