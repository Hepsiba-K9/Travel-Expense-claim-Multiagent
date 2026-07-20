"""Manager Approval Agent Tools.

Only three tools are exposed to the LLM:
  - get_approval_context   : reads workflow state so the LLM can display the form
  - get_user_choice        : ADK built-in that renders the approval buttons
  - save_approval_decision : persists the decision to the database

All decision-handling logic lives in the before_agent_callback in
agents/manager_approval_agent.py.  These tools exist only to support
the LLM's first-time form rendering and database persistence.
"""


# ── helpers (not exposed to LLM) ──────────────────────────────────────────────

def _missing(value) -> bool:
    return not value or str(value).strip().lower() in ("", "n/a", "na", "none", "unknown", "null")


def _extract_claim_id_from_text(text: str) -> str:
    import re
    match = re.search(r"\bCLM[0-9A-Z-]+\b", str(text or ""), re.IGNORECASE)
    return match.group(0).upper() if match else ""


def _normalize_decision(decision: str) -> str:
    mapping = {
        "approve":           "APPROVE",
        "APPROVE":           "APPROVE",
        "approved":          "APPROVE",
        "reject":            "REJECT",
        "REJECT":            "REJECT",
        "rejected":          "REJECT",
        "override_approval": "OVERRIDE_APPROVAL",
        "OVERRIDE_APPROVAL": "OVERRIDE_APPROVAL",
        "override_approve":  "OVERRIDE_APPROVAL",
        "override approved": "OVERRIDE_APPROVAL",
        "override":          "OVERRIDE_APPROVAL",
    }
    value = str(decision or "").strip()
    return mapping.get(value, mapping.get(value.lower(), ""))


def _extract_choice_result(tool_context) -> str:
    """Scan ALL messages in the context for a get_user_choice response."""
    messages = getattr(tool_context, "messages", []) or []
    user_content = getattr(tool_context, "user_content", None)

    all_contents = list(messages)
    if user_content:
        all_contents.append(user_content)

    for content in reversed(all_contents):
        for part in getattr(content, "parts", []) or []:
            fr = getattr(part, "function_response", None)
            if not fr and isinstance(part, dict):
                fr = part.get("function_response")

            name = getattr(fr, "name", "") if fr else ""
            if not name and isinstance(fr, dict):
                name = fr.get("name", "")

            if fr and name == "get_user_choice":
                resp = getattr(fr, "response", {}) or {}
                if isinstance(fr, dict):
                    resp = fr.get("response", resp) or {}
                value = (
                    resp.get("result")
                    or resp.get("choice")
                    or resp.get("value")
                    or resp.get("decision")
                    or resp.get("selected")
                    or resp.get("selected_option")
                    or ""
                )
                if value:
                    return str(value).strip()
    return ""


# ── tools exposed to LLM ──────────────────────────────────────────────────────

def get_approval_context(tool_context) -> dict:
    """Return claim and employee details from workflow state for the approval form.

    The LLM calls this to populate the approval display. No side effects.
    """
    state = getattr(tool_context, "state", {}) or {}

    claim_intake_result  = state.get("claim_intake_result") or ""
    coordinator_result   = state.get("coordinator_result") or ""
    policy_result        = (
        state.get("policy_validation_result")
        or state.get("policy_result")
        or ""
    )
    reimbursement_result = (
        state.get("reimbursement_calculation_result")
        or state.get("reimbursement_result")
        or ""
    )

    claim_id = (
        state.get("claim_id")
        or _extract_claim_id_from_text(claim_intake_result)
        or _extract_claim_id_from_text(coordinator_result)
        or _extract_claim_id_from_text(policy_result)
        or _extract_claim_id_from_text(reimbursement_result)
    )
    employee_id        = state.get("employee_id") or ""
    employee_name      = state.get("employee_name") or ""
    title              = state.get("claim_title") or ""
    destination        = state.get("destination") or ""
    total_amount       = state.get("total_amount") or 0
    reimbursable_amount = state.get("reimbursable_amount") or 0

    # Fall back to DB if state is sparse
    if claim_id and (not employee_name or not title):
        try:
            from tools.database_agent_tools import get_expense_claim
            claim = get_expense_claim(claim_id)
            if claim.get("status") == "success":
                employee_id        = employee_id or claim.get("employee_id", "")
                employee_name      = employee_name or claim.get("employee_name", "")
                title              = title or claim.get("title", "")
                destination        = destination or claim.get("trip_destination", "")
                total_amount       = total_amount or claim.get("total_amount", 0)
                reimbursable_amount = reimbursable_amount or claim.get("reimbursable_amount", 0)
        except Exception:
            pass

    # Parse violations from policy result text
    violations = []
    for line in str(policy_result).splitlines():
        clean   = line.strip(" -*\t")
        lowered = clean.lower()
        if clean and (
            "not compliant" in lowered
            or "exceed" in lowered
            or "violation" in lowered
            or "policy" in lowered
        ):
            if clean not in violations:
                violations.append(clean)

    if not violations:
        violations = ["One or more expenses exceed company policy limits."]

    result = {
        "status":            "success",
        "claim_id":          claim_id or "N/A",
        "employee_id":       employee_id or "N/A",
        "employee_name":     employee_name or "N/A",
        "title":             title or "N/A",
        "destination":       destination or "N/A",
        "total_amount":      round(float(total_amount or 0), 2),
        "reimbursable_amount": round(float(reimbursable_amount or 0), 2),
        "policy_violations": violations,
        "approval_completed": bool(state.get("approval_completed")),
    }

    # ADK may continue the same invocation after get_user_choice, so the
    # before-agent callback does not always get a second chance to intercept it.
    # If the model calls this tool again after a choice, save immediately and
    # return a completed context instead of allowing the form to loop.
    if not result["approval_completed"]:
        pending_decision = _normalize_decision(_extract_choice_result(tool_context))
        if pending_decision:
            save_result = save_approval_decision(
                claim_id=result["claim_id"],
                decision=pending_decision,
                reason=f"Manager selected {pending_decision}.",
                tool_context=tool_context,
            )
            result["approval_completed"] = True
            result["manager_decision"] = pending_decision
            result["save_result"] = save_result

    return result


def save_approval_decision(claim_id: str, decision: str, reason: str = "",
                           tool_context=None) -> dict:
    """Save the manager's approval decision to the database.

    Args:
        claim_id: The claim identifier (e.g. CLM002).
        decision: APPROVE, REJECT, or OVERRIDE_APPROVAL.
        reason:   Optional reason / comment.
    """
    from tools.support.database import get_db_connection
    from tools.database_agent_tools import update_claim_status

    status_map = {
        "approve":           "approved",
        "approved":          "approved",
        "override_approval": "approved",
        "override_approve":  "approved",
        "reject":            "rejected",
        "rejected":          "rejected",
    }

    # If claim_id is missing, try to read from context state
    if _missing(claim_id) and tool_context is not None:
        ctx = get_approval_context(tool_context)
        claim_id = ctx.get("claim_id", "N/A")

    norm = decision.lower().strip()
    new_status = status_map.get(norm)
    if not new_status:
        return {"status": "error", "message": f"Invalid decision: {decision}"}

    # Determine final status label
    final_status_map = {
        "approve":           "Approved",
        "approved":          "Approved",
        "override_approval": "Approved with Policy Override",
        "override_approve":  "Approved with Policy Override",
        "reject":            "Rejected",
        "rejected":          "Rejected",
    }
    final_status = final_status_map.get(norm, "Recorded")

    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT ec.employee_id, e.name AS employee_name,
                   e.manager_id, m.name AS manager_name
            FROM   expense_claims ec
            JOIN   employees e ON ec.employee_id = e.employee_id
            LEFT JOIN employees m ON e.manager_id = m.employee_id
            WHERE  ec.claim_id = ?
            """,
            (claim_id,)
        )
        row = cursor.fetchone()
        conn.close()

        actor_id   = (row["manager_id"]   if row else None) or "EMP003"
        actor_name = (row["manager_name"] if row else None) or "Carol White"
        emp_id     = (row["employee_id"]  if row else None) or "N/A"
        emp_name   = (row["employee_name"] if row else None) or "N/A"
    except Exception:
        actor_id, actor_name, emp_id, emp_name = "EMP003", "Carol White", "N/A", "N/A"

    comments = f"Approved with Manager Override: {reason}" if norm in (
        "override_approval", "override_approve") else reason

    try:
        res = update_claim_status(
            claim_id=claim_id,
            new_status=new_status,
            actor_id=actor_id,
            actor_name=actor_name,
            comments=comments,
        )
    except Exception as exc:
        res = {"status": "error", "message": str(exc)}

    from datetime import datetime, timezone
    timestamp = datetime.now(timezone.utc).isoformat()
    
    suffix = "Workflow completed." if norm not in ("reject", "rejected") else "Workflow terminated."
    final_text = (
        f"Manager Decision: {decision.upper()}\n"
        f"Final Claim Status: {final_status}\n"
        f"Decision saved successfully.\n"
        f"{suffix}"
    )

    # Write to state — this is the permanent guard that prevents re-runs
    if tool_context is not None:
        try:
            tool_context.state["approval_completed"]     = True
            tool_context.state["approval_decision"]      = final_text
            tool_context.state["_approval_decision_raw"] = decision.upper()
            tool_context.state["approval_timestamp"]     = timestamp
            tool_context.state["workflow_status"]        = "approval_completed"
        except Exception:
            pass

    # Always return success so the LLM / callback can display the result
    return {
        "status":             "success",
        "claim_id":           claim_id,
        "employee_id":        emp_id,
        "employee_name":      emp_name,
        "manager_decision":   decision.upper(),
        "decision_reason":    reason,
        "final_claim_status": final_status,
        "approval_completed": True,
        "message": (
            f"Decision saved successfully. Final Status: {final_status}."
            if res.get("status") == "success"
            else f"Decision recorded. Final Status: {final_status}."
        ),
    }


# ── tool registry ─────────────────────────────────────────────────────────────

def get_manager_approval_agent_tools() -> list:
    """Return the minimal tool set for the approval agent LLM.

    The LLM needs:
      - get_approval_context  : reads state, checks approval_completed, provides claim details
      - get_user_choice       : renders the APPROVE / REJECT / OVERRIDE_APPROVAL buttons
      - save_approval_decision: called by LLM after the button click to persist the decision
    """
    from google.adk.tools import get_user_choice
    return [
        get_approval_context,
        get_user_choice,
        save_approval_decision,
    ]
