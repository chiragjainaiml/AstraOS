from app.core.config import DATABASE_PATH
from app.core.database import get_connection, initialize_database


def set_setting(key, value, db_path=DATABASE_PATH):
    if not isinstance(key, str) or not key.strip():
        raise ValueError("Setting key cannot be empty.")

    if not isinstance(value, str):
        raise ValueError("Setting value must be a string.")

    initialize_database(db_path)

    with get_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO settings (key, value)
            VALUES (?, ?)
            ON CONFLICT(key)
            DO UPDATE SET value = excluded.value
            """,
            (key.strip(), value)
        )

    return True


def get_setting(key, default=None, db_path=DATABASE_PATH):
    with get_connection(db_path) as connection:
        row = connection.execute(
            "SELECT value FROM settings WHERE key = ?",
            (key,)
        ).fetchone()

    return row["value"] if row else default


def get_all_settings(db_path=DATABASE_PATH):
    with get_connection(db_path) as connection:
        rows = connection.execute(
            "SELECT key, value FROM settings ORDER BY key"
        ).fetchall()

    return {row["key"]: row["value"] for row in rows}


def delete_setting(key, db_path=DATABASE_PATH):
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            "DELETE FROM settings WHERE key = ?",
            (key,)
        )

    return cursor.rowcount > 0
