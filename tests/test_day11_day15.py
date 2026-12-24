import pytest
from app.modules.automation.service import build_organization_plan, execute_organization_plan
from app.modules.assistant.service import send_message, get_chat_history, clear_chat_history
from app.modules.system_monitor.advanced_service import get_system_snapshot, get_top_processes

def test_system_snapshot():
    data = get_system_snapshot()
    assert 0 <= data["cpu_percent"] <= 100
    assert 0 <= data["memory_percent"] <= 100
    assert 0 <= data["disk_percent"] <= 100
    assert data["cpu_cores"] >= 1 and data["uptime_seconds"] >= 0

def test_top_processes():
    assert len(get_top_processes(3)) <= 3

def test_automation_preview_is_non_destructive(tmp_path):
    src = tmp_path/"photo.jpg"; src.write_bytes(b"image")
    plan = build_organization_plan(tmp_path)
    assert plan[0]["category"] == "Images" and src.exists()
    assert not (tmp_path/"Images"/"photo.jpg").exists()

def test_automation_requires_confirmation(tmp_path):
    src = tmp_path/"notes.txt"; src.write_text("hello")
    with pytest.raises(PermissionError): execute_organization_plan(build_organization_plan(tmp_path))
    assert src.exists()

def test_automation_moves_only_after_confirmation(tmp_path):
    src = tmp_path/"notes.txt"; src.write_text("hello")
    result = execute_organization_plan(build_organization_plan(tmp_path), confirm=True, db_path=tmp_path/"activity.db")
    assert len(result["moved"]) == 1 and (tmp_path/"Documents"/"notes.txt").exists()

def test_assistant_persists_history(tmp_path):
    db = tmp_path/"assistant.db"
    assert "Hello" in send_message("hello", db_path=db)
    assert [x["role"] for x in get_chat_history(db_path=db)] == ["user","assistant"]

def test_assistant_python_help(tmp_path):
    assert "Python tip" in send_message("help me with Python", db_path=tmp_path/"python.db")

def test_assistant_clear_history(tmp_path):
    db = tmp_path/"clear.db"; send_message("hello", db_path=db)
    assert clear_chat_history(db_path=db) and get_chat_history(db_path=db) == []
