# Travel Expense Agent

Multi-agent travel expense claim system built with Python 3.12, Google ADK 2.x,
SQLite, and uv. The root agent coordinates policy validation, reimbursement
calculation, manager approval, and database persistence.

## Agents

- `orchestrator_agent`: main ADK root agent and router.
- `policy_agent`: validates categories, limits, receipts, and approval needs.
- `reimbursement_agent`: computes USD conversion, mileage, per diem, caps, and totals.
- `manager_approval_agent`: human-in-the-loop approval using ADK input tools.
- Database tools: retrieve employees/claims and persist approved claims without a database agent.
- `sequential_expense_workflow`: ADK `SequentialAgent` demo.
- `parallel_expense_workflow`: ADK `ParallelAgent` demo for policy and employee lookup.

## Setup

```powershell
uv sync
Copy-Item .env.template .env
```

Edit `.env` with either `GOOGLE_API_KEY` for AI Studio or Vertex AI settings.
For local testing, keep:

```env
DB_PATH=database/travel_expense.db
```

Initialize the SQLite database:

```powershell
.\.venv\Scripts\python.exe database\init_db.py --db-path database\travel_expense.db
```

## Run With ADK Web

From the project root:

```powershell
.\.venv\Scripts\adk.exe web adk_apps
```

Open the URL printed by ADK Web and select one of these valid ADK app wrappers:

- `travel_expense_agent`: root router with specialist sub-agents.
- `sequential_expense_workflow`: standalone `SequentialAgent` workflow.
- `parallel_expense_workflow`: standalone `ParallelAgent` workflow.

## ADK Nodes and Graphs

In Google ADK 2.x, the UI graph is created from agents and workflows:

- `Agent` nodes are LLM agents such as `policy_agent` and `reimbursement_agent`.
- `SequentialAgent` creates a sequential workflow node and runs its `sub_agents` in order.
- `ParallelAgent` creates a parallel workflow node and runs its `sub_agents` concurrently.
- Function tools appear as tool/function nodes under the agent that owns them.

This project keeps the normal router and workflow demos as separate ADK apps:

- `travel_expense_agent` shows the root orchestrator graph.
- `sequential_expense_workflow` shows the sequential workflow graph.
- `parallel_expense_workflow` shows the parallel workflow graph.

The workflow graph code is in `workflows/expense_workflows.py`. The selectable ADK app wrappers are in `adk_apps/`.

## Smoke Tests

```powershell
.\.venv\Scripts\python.exe -c "from agent import root_agent; print(root_agent.name)"
.\.venv\Scripts\python.exe -c "from tools.database_agent_tools import get_employee_info; print(get_employee_info('EMP001'))"
```

## Sample Prompts

Sequential execution:

```text
Run the sequential expense workflow for employee EMP001. Trip title: NYC Conference.
Destination: New York, NY. Dates: 2026-07-01 to 2026-07-03. Expenses:
flight 1200 USD with receipt, hotel 780 USD for 3 nights with receipt, meals 210 USD for 3 days with receipt.
```

Parallel execution:

```text
Run the parallel expense workflow for employee EMP002 with these expenses:
flight 480 USD, hotel 420 USD for 2 nights, entertainment 175 USD. Also retrieve employee information.
```

Human-in-the-loop approval:

```text
Submit a travel claim for EMP001 over 500 USD and request manager approval before saving.
Use APPROVE when the manager decision is requested.
```

Database retrieval:

```text
Get claim CLM001 from the database and summarize the claim items and approval history.
```

Computation:

```text
Calculate reimbursement for 150 business miles and a 2-night hotel bill of 520 USD.
```

Data persistence:

```text
After approval, save a claim for EMP001 with title "Client Workshop", destination Chicago,
dates 2026-07-10 to 2026-07-12, total 900 USD, reimbursable 850 USD, and two itemized expenses.
```

## Deliverables Checklist

1. Source code:
   - Agents: `agents/`
   - Tools/functions: `tools/`
   - Workflow graph builders: `workflows/expense_workflows.py`
   - ADK app wrappers: `adk_apps/`

2. SQLite database initialization script:
   - `database/init_db.py`
   - Schema: `database/schema.sql`
   - Seed data: `database/seed_data.sql`

3. README with setup instructions:
   - This file.

4. Sample prompts:
   - See "Sample Prompts" above.

5. Demonstration coverage:
   - Sequential execution: select `sequential_expense_workflow`.
   - Parallel execution: select `parallel_expense_workflow`.
   - Human-in-the-loop interactions: use the manager approval prompt.
   - Database retrieval: use the employee or claim lookup prompts.
   - Computation: use reimbursement or mileage prompts.
   - Data persistence: use the approved claim save prompt.

## Deployment Note

For GCP Agent Engine deployment, use the same `agent.py` root export and configure
Vertex AI environment variables:

```env
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```
