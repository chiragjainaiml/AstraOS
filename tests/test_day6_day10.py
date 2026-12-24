from app.modules.file_manager.service import classify_file, list_directory, search_files, find_duplicates, preview_move, move_item, rename_item
from app.modules.app_launcher.service import discover_shortcuts
from app.services.task_service import create_task, list_tasks, complete_task

def test_file_categories():
    assert classify_file("photo.png") == "Images"
    assert classify_file("notes.pdf") == "Documents"
    assert classify_file("script.py") == "Code"

def test_file_browse_search_and_duplicates(tmp_path):
    (tmp_path / "one.txt").write_text("same")
    (tmp_path / "two.txt").write_text("same")
    (tmp_path / "photo.png").write_bytes(b"png")
    assert len(list_directory(tmp_path)) == 3
    assert len(search_files(tmp_path, "one")) == 1
    assert len(find_duplicates(tmp_path)) == 1

def test_safe_move_and_rename(tmp_path):
    source = tmp_path / "old.txt"
    source.write_text("hello")
    destination = tmp_path / "folder" / "new.txt"
    assert preview_move(source, destination)["ready"]
    assert move_item(source, destination, confirm=False)["moved"] is False
    assert source.exists()
    assert move_item(source, destination, confirm=True)["moved"] is True
    renamed = rename_item(destination, "final.txt", confirm=True)
    assert renamed["renamed"] is True
    assert (tmp_path / "folder" / "final.txt").exists()

def test_task_manager_database_integration(tmp_path):
    db = tmp_path / "tasks.db"
    task_id = create_task("AstraOS task UI test", db_path=db)
    assert list_tasks(db_path=db)[0]["id"] == task_id
    assert complete_task(task_id, db)["status"] == "completed"

def test_launcher_discovery_returns_list():
    assert isinstance(discover_shortcuts(), list)
