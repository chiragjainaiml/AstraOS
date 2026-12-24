from datetime import date
from pathlib import Path

from app.core.config import DATABASE_PATH
from app.core.database import get_connection, initialize_database


VALID_PRIORITIES = {"low", "medium", "high"}
VALID_STATUSES = {"pending", "completed"}


def _validate_title(title):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Task title cannot be empty.")
    return title.strip()


def _validate_priority(priority):
    if priority not in VALID_PRIORITIES:
        raise ValueError("Priority must be low, medium, or high.")


def _validate_status(status):
    if status not in VALID_STATUSES:
        raise ValueError("Status must be pending or completed.")


def _validate_due_date(due_date):
    if due_date is not None:
        try:
            date.fromisoformat(due_date)
        except (ValueError, TypeError):
            raise ValueError("Due date must use YYYY-MM-DD format.")


def create_task(
    title,
    description="",
    priority="medium",
    due_date=None,
    db_path=DATABASE_PATH
):
    title = _validate_title(title)
    _validate_priority(priority)
    _validate_due_date(due_date)

    initialize_database(db_path)

    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO tasks (title, description, priority, due_date)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, priority, due_date)
        )
        return cursor.lastrowid


def get_task(task_id, db_path=DATABASE_PATH):
    with get_connection(db_path) as connection:
        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

    return dict(row) if row else None


def list_tasks(
    status=None,
    priority=None,
    search=None,
    db_path=DATABASE_PATH
):
    if status is not None:
        _validate_status(status)

    if priority is not None:
        _validate_priority(priority)

    query = "SELECT * FROM tasks WHERE 1=1"
    parameters = []

    if status:
        query += " AND status = ?"
        parameters.append(status)

    if priority:
        query += " AND priority = ?"
        parameters.append(priority)

    if search and search.strip():
        query += " AND (title LIKE ? OR description LIKE ?)"
        term = f"%{search.strip()}%"
        parameters.extend([term, term])

    query += " ORDER BY created_at DESC, id DESC"

    with get_connection(db_path) as connection:
        rows = connection.execute(
            query, parameters
        ).fetchall()

    return [dict(row) for row in rows]


def update_task(task_id, db_path=DATABASE_PATH, **fields):
    allowed = {
        "title", "description", "priority", "due_date", "status"
    }

    if not fields:
        raise ValueError("No task fields supplied.")

    unknown = set(fields) - allowed
    if unknown:
        raise ValueError(f"Unsupported fields: {unknown}")

    if "title" in fields:
        fields["title"] = _validate_title(fields["title"])

    if "priority" in fields:
        _validate_priority(fields["priority"])

    if "status" in fields:
        _validate_status(fields["status"])

    if "due_date" in fields:
        _validate_due_date(fields["due_date"])

    assignments = ", ".join(
        f"{field} = ?" for field in fields
    )
    values = list(fields.values()) + [task_id]

    with get_connection(db_path) as connection:
        cursor = connection.execute(
            f"UPDATE tasks SET {assignments} WHERE id = ?",
            values
        )

        if cursor.rowcount == 0:
            raise ValueError("Task not found.")

    return get_task(task_id, db_path)


def complete_task(task_id, db_path=DATABASE_PATH):
    return update_task(
        task_id, db_path=db_path, status="completed"
    )


def delete_task(task_id, db_path=DATABASE_PATH):
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError("Task not found.")

    return True
