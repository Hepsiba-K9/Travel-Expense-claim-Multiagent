"""Manager Approval Agent — Human-in-the-Loop one-time checkpoint.

Callback decision tree (fires BEFORE the LLM on every invocation):
───────────────────────────────────────────────────────────────────
Case A: state["approval_completed"] is True
   → Manager already decided.  Return result.  LLM never runs.

Case B: User TYPED a valid decision word (approve / reject / override_approval)
   → Intercept it, save to DB + state, return result.  LLM never runs.
   → This prevents the loop where typed text causes the form to re-display.

Case C: A get_user_choice function_response is present (button click)
   → Intercept it, save to DB + state, return result.  LLM never runs.

Case D: First visit — no decision, no typed text
   → Return None — let the LLM run to display the form.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

log = logging.getLogger(__name__)

from config.settings import settings
from config.generation import DETERMINISTIC_GENERATION_CONFIG
from prompts.manager_approval_agent_prompts import (
    MANAGER_APPROVAL_AGENT_NAME,
    MANAGER_APPROVAL_AGENT_DESCRIPTION,
    MANAGER_APPROVAL_AGENT_INSTRUCTION,
)

DEFAULT_MODEL = settings.gemini_model

_DECISION_MAP = {
    "approve":           "APPROVE",
    "approved":          "APPROVE",
    "1":                 "APPROVE",
    "reject":            "REJECT",
    "rejected":          "REJECT",
    "2":                 "REJECT",
    "override_approval": "OVERRIDE_APPROVAL",
    "override_approve":  "OVERRIDE_APPROVAL",
    "override approved": "OVERRIDE_APPROVAL",
    "override":          "OVERRIDE_APPROVAL",
    "3":                 "OVERRIDE_APPROVAL",
}

_STATUS_LABEL = {
    "APPROVE":           "Approved",
    "REJECT":            "Rejected",
    "OVERRIDE_APPROVAL": "Approved with Policy Override",
}

_REASON_MAP = {
    "APPROVE":           "Claim approved by manager.",
    "REJECT":            "Claim rejected due to policy violations.",
    "OVERRIDE_APPROVAL": "Policy exception approved by manager.",
}


def _normalize(text: str) -> str:
    return _DECISION_MAP.get(str(text).strip().lower(), "")


def _extract_typed_text(ctx) -> str:
    """Return plain text from user_content if the user typed a message."""
    user_content = getattr(ctx, "user_content", None)
    if not user_content:
        return ""
    for part in getattr(user_content, "parts", []) or []:
        # Only look at plain text parts — skip function responses
        if getattr(part, "function_response", None):
            continue
        text = getattr(part, "text", "") or ""
        if text.strip():
            return text.strip()
    return ""


def _extract_choice_response(ctx) -> str:
    """Return the selected value from a get_user_choice function response."""
    user_content = getattr(ctx, "user_content", None)
    messages = getattr(ctx, "messages", []) or []

    all_contents = list(messages)
    if user_content:
        all_contents.append(user_content)

    for content in reversed(all_contents):
        for part in getattr(content, "parts", []) or []:
            fr = getattr(part, "function_response", None)
            if fr and getattr(fr, "name", "") == "get_user_choice":
                response = getattr(fr, "response", {}) or {}
                value = (
                    response.get("result")
                    or response.get("choice")
                    or response.get("value")
                    or response.get("decision")
                    or ""
                )
                if value:
                    return str(value).strip()
    return ""


def _save_and_respond(ctx, decision: str) -> "types.Content":
    """Save the decision to state + DB and return the final result content."""
    from google.genai import types
    from tools.manager_approval_agent_tools import get_approval_context, save_approval_decision

    approval_ctx = get_approval_context(ctx)
    claim_id  = approval_ctx.get("claim_id", "N/A")
    emp_name  = approval_ctx.get("employee_name", "N/A")
    emp_id    = approval_ctx.get("employee_id", "N/A")

    save_approval_decision(
        claim_id=claim_id,
        decision=decision,
        reason=_REASON_MAP.get(decision, ""),
        tool_context=ctx,
    )

    final_status = _STATUS_LABEL.get(decision, decision)
    suffix = "Workflow terminated." if decision == "REJECT" else "Workflow completed."

    result_text = (
        f"Manager Decision: {decision}\n"
        f"Final Claim Status: {final_status}\n"
        f"Decision saved successfully.\n"
        f"{suffix}"
    )

    # Also write to state directly in case save_approval_decision missed it
    timestamp = datetime.now(timezone.utc).isoformat()
    try:
        ctx.state["approval_completed"]     = True
        ctx.state["approval_decision"]      = result_text
        ctx.state["_approval_decision_raw"] = decision
        ctx.state["approval_timestamp"]     = timestamp
        ctx.state["workflow_status"]        = "approval_completed"
    except Exception:
        pass

    return types.Content(role="model", parts=[types.Part(text=result_text)])


def approval_node_callback(context=None, callback_context=None, **_kwargs):
    """Before-agent callback — the single gate for the approval lifecycle."""
    from google.genai import types

    ctx = context or callback_context
    if ctx is None:
        return None

    state = getattr(ctx, "state", {}) or {}

    # ── DEBUG LOGGING ─────────────────────────────────────────────────────────
    try:
        debug_path = Path("callback_debug.txt")
        with open(debug_path, "a", encoding="utf-8") as f:
            f.write(f"--- CALLBACK RUN AT {datetime.now().isoformat()} ---\n")
            f.write(f"user_content: {getattr(ctx, 'user_content', None)}\n")
            f.write("messages:\n")
            for m in getattr(ctx, "messages", []) or []:
                f.write(f"  {m}\n")
            f.write("\n")
    except Exception as e:
        log.error("Failed to write debug log: %s", e)

    # ── CASE A: already done ──────────────────────────────────────────────────
    if state.get("approval_completed"):
        decision     = state.get("_approval_decision_raw", "")
        final_status = _STATUS_LABEL.get(decision, "Recorded")
        msg = (
            "Manager has already made a decision.\n\n"
            f"Decision: {decision}\n"
            f"Final Status: {final_status}\n"
            "Approval node skipped."
        )
        log.info("[approval_callback] CASE A: already completed.")
        return types.Content(role="model", parts=[types.Part(text=msg)])

    # CASE B: the manager typed approve / reject / override instead of using the UI.
    typed_decision = _normalize(_extract_typed_text(ctx))
    if typed_decision:
        log.info("[approval_callback] CASE B: typed decision=%s.", typed_decision)
        return _save_and_respond(ctx, typed_decision)

    # CASE C: the manager clicked one of the get_user_choice buttons.
    choice_decision = _normalize(_extract_choice_response(ctx))
    if choice_decision:
        log.info("[approval_callback] CASE C: choice decision=%s.", choice_decision)
        return _save_and_respond(ctx, choice_decision)

    # First visit: let the LLM render the approval form and get_user_choice.
    log.info("[approval_callback] Letting LLM handle the turn.")
    return None


def build_manager_approval_agent() -> Any:
    from google.adk import Agent
    from tools.manager_approval_agent_tools import get_manager_approval_agent_tools

    return Agent(
        name=MANAGER_APPROVAL_AGENT_NAME,
        model=DEFAULT_MODEL,
        description=MANAGER_APPROVAL_AGENT_DESCRIPTION,
        instruction=MANAGER_APPROVAL_AGENT_INSTRUCTION,
        tools=get_manager_approval_agent_tools(),
        generate_content_config=DETERMINISTIC_GENERATION_CONFIG,
        output_key="approval_decision",
        before_agent_callback=approval_node_callback,
    )
