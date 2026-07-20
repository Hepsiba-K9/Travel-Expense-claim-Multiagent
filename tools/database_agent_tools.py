"""Tools for the Database Agent."""

import math
import uuid
from datetime import datetime

from config.constants import VALID_CATEGORIES
from tools.support.database import get_db_connection


def get_employee_info(employee_id: str) -> dict:
    """Retrieve employee information from the database.

    Args:
        employee_id: The unique employee identifier (e.g., EMP001)

    Returns:
        dict: Employee details including name, role, department, and expense limit
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT e.*, m.name as manager_name, m.email as manager_email
            FROM employees e
            LEFT JOIN employees m ON e.manager_id = m.employee_id
            WHERE e.employee_id = ?
            """,
            (employee_id,)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            return {
                "status": "error",
                "message": f"Employee '{employee_id}' not found in database.",
            }

        return {
            "status": "success",
            "employee_id": row["employee_id"],
            "name": row["name"],
            "email": row["email"],
            "department": row["department"],
            "role": row["role"],
            "manager_id": row["manager_id"],
            "manager_name": row["manager_name"],
            "manager_email": row["manager_email"],
            "expense_limit": row["expense_limit"],
        }
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


def search_employee_by_name(name: str) -> dict:
    """Search for an employee by their full or partial name.

    Args:
        name: Full or partial name to search for (e.g., "Bob Smith", "Bob", "Smith")

    Returns:
        dict: Matching employee details including manager information
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT e.*, m.name as manager_name, m.email as manager_email
            FROM employees e
            LEFT JOIN employees m ON e.manager_id = m.employee_id
            WHERE e.name LIKE ?
            """,
            (f"%{name}%",)
        )
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return {
                "status": "error",
                "message": f"No employee found matching name '{name}'.",
            }

        results = []
        for row in rows:
            results.append({
                "employee_id": row["employee_id"],
                "name": row["name"],
                "email": row["email"],
                "department": row["department"],
                "role": row["role"],
                "manager_id": row["manager_id"],
                "manager_name": row["manager_name"],
                "manager_email": row["manager_email"],
                "expense_limit": row["expense_limit"],
            })

        return {
            "status": "success",
            "matches": len(results),
            "employees": results,
        }
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


def get_expense_claim(claim_id: str) -> dict:
    """Retrieve a specific expense claim with all its items.

    Args:
        claim_id: The unique claim identifier (e.g., CLM001)

    Returns:
        dict: Complete claim details including all expense items
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT ec.*, e.name as employee_name, e.email as employee_email,
                   e.department, e.role
            FROM expense_claims ec
            JOIN employees e ON ec.employee_id = e.employee_id
            WHERE ec.claim_id = ?
            """,
            (claim_id,)
        )
        claim_row = cursor.fetchone()

        if not claim_row:
            conn.close()
            return {
                "status": "error",
                "message": f"Claim '{claim_id}' not found.",
            }

        cursor.execute(
            "SELECT * FROM expense_items WHERE claim_id = ? ORDER BY created_at",
            (claim_id,)
        )
        items = [dict(row) for row in cursor.fetchall()]

        cursor.execute(
            "SELECT * FROM approval_history WHERE claim_id = ? ORDER BY created_at",
            (claim_id,)
        )
        history = [dict(row) for row in cursor.fetchall()]

        conn.close()

        return {
            "status": "success",
            "claim_id": claim_row["claim_id"],
            "employee_id": claim_row["employee_id"],
            "employee_name": claim_row["employee_name"],
            "employee_email": claim_row["employee_email"],
            "department": claim_row["department"],
            "title": claim_row["title"],
            "description": claim_row["description"],
            "trip_destination": claim_row["trip_destination"],
            "trip_start_date": claim_row["trip_start_date"],
            "trip_end_date": claim_row["trip_end_date"],
            "total_amount": claim_row["total_amount"],
            "reimbursable_amount": claim_row["reimbursable_amount"],
            "currency": claim_row["currency"],
            "claim_status": claim_row["status"],
            "submitted_at": claim_row["submitted_at"],
            "approved_at": claim_row["approved_at"],
            "items": items,
            "approval_history": history,
        }
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


def get_claims_for_employee(employee_id: str, status_filter: str = None) -> dict:
    """Retrieve all expense claims for a specific employee.

    Args:
        employee_id: The employee's unique identifier
        status_filter: Optional status to filter claims (pending, approved, rejected, etc.)

    Returns:
        dict: List of expense claims for the employee
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if status_filter:
            cursor.execute(
                """
                SELECT claim_id, title, description, trip_destination, total_amount,
                       reimbursable_amount, currency, status, submitted_at, created_at
                FROM expense_claims
                WHERE employee_id = ? AND status = ?
                ORDER BY created_at DESC
                """,
                (employee_id, status_filter)
            )
        else:
            cursor.execute(
                """
                SELECT claim_id, title, description, trip_destination, total_amount,
                       reimbursable_amount, currency, status, submitted_at, created_at
                FROM expense_claims
                WHERE employee_id = ?
                ORDER BY created_at DESC
                """,
                (employee_id,)
            )

        claims = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return {
            "status": "success",
            "employee_id": employee_id,
            "claims": claims,
            "total_claims": len(claims),
            "filter_applied": status_filter,
        }
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


def save_expense_claim(
    employee_id: str,
    title: str,
    description: str,
    trip_destination: str,
    trip_start_date: str,
    trip_end_date: str,
    total_amount: float,
    reimbursable_amount: float,
    approval_decision: str,
    currency: str = "USD",
    items: list = None,
) -> dict:
    """Save a new expense claim to the database.

    Args:
        employee_id: The employee submitting the claim
        title: Brief title for the claim
        description: Detailed description of the business purpose
        trip_destination: Destination city/country
        trip_start_date: Start date (YYYY-MM-DD format)
        trip_end_date: End date (YYYY-MM-DD format)
        total_amount: Total expenses submitted
        reimbursable_amount: Total amount to be reimbursed
        approval_decision: Explicit human decision (APPROVE, APPROVED, or OVERRIDE_APPROVE)
        currency: Currency code (default: USD)
        items: List of expense items to save

    Returns:
        dict: Result with new claim ID and saved record details
    """
    decision = str(approval_decision).strip().lower()
    if decision not in {"approve", "approved", "override_approve", "override approved"}:
        return {
            "status": "error",
            "message": (
                "Claim was not saved. Use APPROVE for compliant claims or "
                "OVERRIDE_APPROVE when the manager intentionally saves despite policy violations."
            ),
        }
    if not employee_id or not employee_id.strip():
        return {"status": "error", "message": "employee_id is required."}
    if not title or not title.strip():
        return {"status": "error", "message": "Claim title is required."}
    try:
        total_amount = float(total_amount)
        reimbursable_amount = float(reimbursable_amount)
    except (TypeError, ValueError):
        return {"status": "error", "message": "Claim amounts must be numeric."}
    if not math.isfinite(total_amount) or total_amount <= 0:
        return {"status": "error", "message": "total_amount must be a positive finite number."}
    if not math.isfinite(reimbursable_amount) or reimbursable_amount < 0:
        return {"status": "error", "message": "reimbursable_amount must be a non-negative finite number."}
    if reimbursable_amount > total_amount:
        return {"status": "error", "message": "reimbursable_amount cannot exceed total_amount."}

    try:
        start = datetime.strptime(trip_start_date, "%Y-%m-%d").date()
        end = datetime.strptime(trip_end_date, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return {"status": "error", "message": "Trip dates must use YYYY-MM-DD format."}
    if end < start:
        return {"status": "error", "message": "trip_end_date cannot be before trip_start_date."}

    items = items or []
    for index, item in enumerate(items, start=1):
        category = str(item.get("category", "")).lower().strip()
        if category not in VALID_CATEGORIES:
            return {"status": "error", "message": f"Item {index} has invalid category '{category}'."}
        try:
            item_amount = float(item.get("amount", 0))
            item_reimbursable = float(item.get("reimbursable_amount", item_amount))
        except (TypeError, ValueError):
            return {"status": "error", "message": f"Item {index} amounts must be numeric."}
        if not math.isfinite(item_amount) or item_amount <= 0:
            return {"status": "error", "message": f"Item {index} amount must be positive."}
        if not math.isfinite(item_reimbursable) or not 0 <= item_reimbursable <= item_amount:
            return {"status": "error", "message": f"Item {index} reimbursable amount is invalid."}

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Verify employee exists
        cursor.execute("SELECT employee_id, name FROM employees WHERE employee_id = ?", (employee_id,))
        employee = cursor.fetchone()
        if not employee:
            conn.close()
            return {"status": "error", "message": f"Employee '{employee_id}' not found."}

        # Generate unique claim ID
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        short_id = str(uuid.uuid4())[:4].upper()
        claim_id = f"CLM{timestamp}{short_id}"

        # Insert expense claim
        cursor.execute(
            """
            INSERT INTO expense_claims (
                claim_id, employee_id, title, description, trip_destination,
                trip_start_date, trip_end_date, total_amount, reimbursable_amount,
                currency, status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'submitted', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """,
            (
                claim_id, employee_id, title, description, trip_destination,
                trip_start_date, trip_end_date, total_amount, reimbursable_amount, currency
            )
        )

        # Insert expense items if provided
        items_saved = 0
        if items:
            for item in items:
                cursor.execute(
                    """
                    INSERT INTO expense_items (
                        claim_id, category, description, amount, currency, amount_usd,
                        expense_date, receipt_attached, is_policy_compliant, policy_notes, reimbursable_amount
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        claim_id,
                        item.get("category", "miscellaneous"),
                        item.get("description", ""),
                        item.get("amount", 0),
                        item.get("currency", "USD"),
                        item.get("amount_usd", item.get("amount", 0)),
                        item.get("expense_date", trip_start_date),
                        1 if item.get("has_receipt", False) else 0,
                        1 if item.get("is_compliant", True) else 0,
                        item.get("policy_notes", ""),
                        item.get("reimbursable_amount", item.get("amount", 0)),
                    )
                )
                items_saved += 1

        # Log initial submission to history
        cursor.execute(
            """
            INSERT INTO approval_history (claim_id, action, actor_id, actor_name, comments)
            VALUES (?, 'submitted', ?, ?, ?)
            """,
            (claim_id, employee_id, employee["name"], f"Expense claim submitted: {title}")
        )

        conn.commit()
        conn.close()

        return {
            "status": "success",
            "claim_id": claim_id,
            "employee_id": employee_id,
            "employee_name": employee["name"],
            "title": title,
            "total_amount": round(total_amount, 2),
            "reimbursable_amount": round(reimbursable_amount, 2),
            "currency": currency,
            "items_saved": items_saved,
            "claim_status": "submitted",
            "message": f"Claim {claim_id} successfully saved with {items_saved} expense items.",
        }
    except Exception as e:
        if conn is not None:
            conn.rollback()
        return {"status": "error", "message": f"Database error: {str(e)}"}
    finally:
        if conn is not None:
            conn.close()


def update_claim_status(
    claim_id: str,
    new_status: str,
    actor_id: str,
    actor_name: str,
    comments: str = "",
) -> dict:
    """Update the status of an expense claim.

    Args:
        claim_id: The claim to update
        new_status: New status (pending, submitted, under_review, approved, rejected)
        actor_id: Employee ID of the person taking the action
        actor_name: Name of the person taking the action
        comments: Optional comments about the status change

    Returns:
        dict: Update result with new status details
    """
    valid_statuses = ["pending", "submitted", "under_review", "approved", "rejected"]
    if new_status not in valid_statuses:
        return {
            "status": "error",
            "message": f"Invalid status '{new_status}'. Valid: {', '.join(valid_statuses)}",
        }

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get current claim
        cursor.execute("SELECT * FROM expense_claims WHERE claim_id = ?", (claim_id,))
        claim = cursor.fetchone()
        if not claim:
            conn.close()
            return {"status": "error", "message": f"Claim '{claim_id}' not found."}

        old_status = claim["status"]

        # Map status to action for history
        action_map = {
            "submitted": "submitted",
            "under_review": "reviewed",
            "approved": "approved",
            "rejected": "rejected",
        }
        action = action_map.get(new_status, "reviewed")

        # Update claim
        extra_fields = ""
        extra_values = []
        if new_status == "approved":
            extra_fields = ", approved_at = CURRENT_TIMESTAMP, approved_by = ?"
            extra_values = [actor_id]
        elif new_status == "rejected":
            extra_fields = ", rejection_reason = ?"
            extra_values = [comments]

        cursor.execute(
            f"""
            UPDATE expense_claims
            SET status = ?, updated_at = CURRENT_TIMESTAMP{extra_fields}
            WHERE claim_id = ?
            """,
            [new_status] + extra_values + [claim_id]
        )

        # Log action to history
        cursor.execute(
            """
            INSERT INTO approval_history (claim_id, action, actor_id, actor_name, comments)
            VALUES (?, ?, ?, ?, ?)
            """,
            (claim_id, action, actor_id, actor_name, comments)
        )

        conn.commit()
        conn.close()

        return {
            "status": "success",
            "claim_id": claim_id,
            "previous_status": old_status,
            "new_status": new_status,
            "action": action,
            "actor": actor_name,
            "comments": comments,
            "message": f"Claim {claim_id} status updated from '{old_status}' to '{new_status}'.",
        }
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


def get_expense_statistics(employee_id: str = None) -> dict:
    """Get expense statistics for an employee or all employees.

    Args:
        employee_id: Optional employee ID. If None, returns stats for all employees.

    Returns:
        dict: Expense statistics summary
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if employee_id:
            cursor.execute(
                """
                SELECT
                    COUNT(*) as total_claims,
                    SUM(total_amount) as total_submitted,
                    SUM(reimbursable_amount) as total_reimbursable,
                    SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count,
                    SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending_count,
                    SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END) as rejected_count
                FROM expense_claims
                WHERE employee_id = ?
                """,
                (employee_id,)
            )
        else:
            cursor.execute(
                """
                SELECT
                    COUNT(*) as total_claims,
                    SUM(total_amount) as total_submitted,
                    SUM(reimbursable_amount) as total_reimbursable,
                    SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count,
                    SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending_count,
                    SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END) as rejected_count
                FROM expense_claims
                """
            )

        stats = cursor.fetchone()
        conn.close()

        return {
            "status": "success",
            "scope": f"employee {employee_id}" if employee_id else "all employees",
            "total_claims": stats["total_claims"] or 0,
            "total_submitted_usd": round(stats["total_submitted"] or 0, 2),
            "total_reimbursable_usd": round(stats["total_reimbursable"] or 0, 2),
            "approved_claims": stats["approved_count"] or 0,
            "pending_claims": stats["pending_count"] or 0,
            "rejected_claims": stats["rejected_count"] or 0,
        }
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


def get_database_agent_tools() -> list:
    return [
        get_employee_info,
        search_employee_by_name,
        get_expense_claim,
        get_claims_for_employee,
        save_expense_claim,
        update_claim_status,
        get_expense_statistics,
    ]
