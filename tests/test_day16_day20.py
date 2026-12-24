from pathlib import Path
import sqlite3
import zipfile
import pytest
from app.modules.settings.backup_service import create_backup, list_backups, restore_backup
from app.services.settings_service import set_setting, get_setting
from app.core.database import initialize_database


def test_settings_persist(tmp_path):
    db = tmp_path / "settings.db"
    initialize_database(db)
    set_setting("theme", "light", db_path=db)
    assert get_setting("theme", db_path=db) == "light"


def test_backup_and_restore_database(tmp_path):
    db = tmp_path / "astraos.db"
    backups = tmp_path / "backups"
    initialize_database(db)
    set_setting("theme", "dark", db_path=db)
    archive = create_backup(db_path=db, backup_dir=backups)
    assert archive.exists()
    set_setting("theme", "light", db_path=db)
    restore_backup(archive, db_path=db)
    assert get_setting("theme", db_path=db) == "dark"


def test_list_backups_newest_first(tmp_path):
    folder = tmp_path / "backups"
    folder.mkdir()
    first = create_db_zip(folder / "AstraOS_Backup_1.zip")
    second = create_db_zip(folder / "AstraOS_Backup_2.zip")
    assert set(list_backups(folder)) == {first, second}


def create_db_zip(path):
    db = path.parent / (path.stem + ".db")
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE sample (value TEXT)")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(db, "astraos.db")
    return path


def test_restore_rejects_unexpected_archive_member(tmp_path):
    archive = tmp_path / "bad.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("../outside.txt", "bad")
    with pytest.raises(ValueError):
        restore_backup(archive, db_path=tmp_path / "db.sqlite")


def test_restore_rejects_corrupt_database(tmp_path):
    archive = tmp_path / "corrupt.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("astraos.db", b"not sqlite")
    with pytest.raises(sqlite3.DatabaseError):
        restore_backup(archive, db_path=tmp_path / "db.sqlite")
