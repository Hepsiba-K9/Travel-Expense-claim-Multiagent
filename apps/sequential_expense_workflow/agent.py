"""Sequential expense workflow app."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from apps.sequential_expense_workflow.workflow import build_sequential_expense_workflow


root_agent = build_sequential_expense_workflow()
