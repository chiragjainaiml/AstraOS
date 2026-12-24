from app.core.config import DATABASE_PATH
from app.core.database import get_connection, initialize_database


def add_activity(action, details="", db_path=DATABASE_PATH):
    if not isinstance(action, str) or not action.strip():
        raise ValueError("Activity action cannot be empty.")

    initialize_database(db_path)

    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO activity_logs (action, details)
            VALUES (?, ?)
            """,
            (action.strip(), details)
        )

        return cursor.lastrowid


def get_recent_activities(limit=10, db_path=DATABASE_PATH):
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit must be a positive integer.")

    with get_connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT id, action, details, created_at
            FROM activity_logs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [dict(row) for row in rows]


def clear_activities(db_path=DATABASE_PATH):
    with get_connection(db_path) as connection:
        connection.execute("DELETE FROM activity_logs")

    return True
