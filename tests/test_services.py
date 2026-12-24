import pytest

from app.services.task_service import (
    create_task,
    get_task,
    list_tasks,
    update_task,
    complete_task,
    delete_task,
)

from app.services.settings_service import (
    set_setting,
    get_setting,
    get_all_settings,
    delete_setting,
)

from app.services.activity_service import (
    add_activity,
    get_recent_activities,
    clear_activities,
)


def test_task_create_and_read(tmp_path):
    db = tmp_path / "tasks.db"

    task_id = create_task(
        "Learn Python",
        "Practice daily",
        "high",
        "2026-12-25",
        db
    )

    task = get_task(task_id, db)

    assert task["title"] == "Learn Python"
    assert task["priority"] == "high"
    assert task["status"] == "pending"


def test_task_update_and_complete(tmp_path):
    db = tmp_path / "tasks.db"
    task_id = create_task("Original task", db_path=db)

    updated = update_task(
        task_id,
        db_path=db,
        title="Updated task",
        priority="high"
    )

    assert updated["title"] == "Updated task"
    assert updated["priority"] == "high"

    completed = complete_task(task_id, db)
    assert completed["status"] == "completed"


def test_task_search_and_filters(tmp_path):
    db = tmp_path / "tasks.db"

    create_task("Python practice", priority="high", db_path=db)
    create_task("Math revision", priority="low", db_path=db)

    results = list_tasks(
        priority="high",
        search="Python",
        db_path=db
    )

    assert len(results) == 1
    assert results[0]["title"] == "Python practice"


def test_task_delete(tmp_path):
    db = tmp_path / "tasks.db"
    task_id = create_task("Delete me", db_path=db)

    assert delete_task(task_id, db)
    assert get_task(task_id, db) is None


def test_task_validation(tmp_path):
    db = tmp_path / "tasks.db"

    with pytest.raises(ValueError):
        create_task("", db_path=db)

    with pytest.raises(ValueError):
        create_task("Invalid priority", priority="urgent", db_path=db)

    with pytest.raises(ValueError):
        create_task("Invalid date", due_date="tomorrow", db_path=db)


def test_settings_persistence(tmp_path):
    db = tmp_path / "settings.db"

    set_setting("theme", "dark", db)
    assert get_setting("theme", db_path=db) == "dark"

    set_setting("theme", "light", db)
    assert get_setting("theme", db_path=db) == "light"

    assert get_all_settings(db)["theme"] == "light"
    assert delete_setting("theme", db)
    assert get_setting("theme", "dark", db) == "dark"


def test_activity_logging(tmp_path):
    db = tmp_path / "activity.db"

    add_activity("Task Created", "Python practice", db)

    activities = get_recent_activities(5, db)

    assert len(activities) == 1
    assert activities[0]["action"] == "Task Created"

    clear_activities(db)
    assert get_recent_activities(5, db) == []
