import sqlite3

from app.core.config import get_app_info
from app.core.database import initialize_database, check_database


def test_app_information():
    info = get_app_info()

    assert info["name"] == "AstraOS"
    assert info["version"] == "1.0.0"


def test_database_initialization(tmp_path):
    db_path = tmp_path / "test_astraos.db"

    initialize_database(db_path)

    assert db_path.exists()
    assert check_database(db_path)


def test_database_tables(tmp_path):
    db_path = tmp_path / "test_astraos.db"

    initialize_database(db_path)

    with sqlite3.connect(db_path) as connection:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

    assert {"settings", "tasks", "activity_logs"}.issubset(tables)
