"""Safe local database backup and restore helpers for AstraOS."""
from pathlib import Path
from datetime import datetime
import shutil
import sqlite3
import zipfile

from app.core.config import DATABASE_PATH, BACKUP_DIR, ensure_app_directories

BACKUP_PREFIX = "AstraOS_Backup_"


def create_backup(db_path=DATABASE_PATH, backup_dir=BACKUP_DIR):
    db_path = Path(db_path)
    backup_dir = Path(backup_dir)

    ensure_app_directories()

    if not db_path.is_file():
        raise FileNotFoundError(f"AstraOS database not found: {db_path}")

    backup_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    target = backup_dir / f"{BACKUP_PREFIX}{stamp}.zip"
    temp_db = backup_dir / f".{stamp}_snapshot.db"

    source = None
    destination = None

    try:
        source = sqlite3.connect(str(db_path))
        destination = sqlite3.connect(str(temp_db))
        source.backup(destination)

        destination.close()
        destination = None

        source.close()
        source = None

        with zipfile.ZipFile(
            target, "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            archive.write(temp_db, "astraos.db")

        return target

    finally:
        if destination is not None:
            destination.close()

        if source is not None:
            source.close()

        temp_db.unlink(missing_ok=True)


def list_backups(backup_dir=BACKUP_DIR):
    folder = Path(backup_dir)

    if not folder.exists():
        return []

    return sorted(
        (
            path for path in folder.glob(f"{BACKUP_PREFIX}*.zip")
            if path.is_file()
        ),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )


def restore_backup(archive_path, db_path=DATABASE_PATH):
    """Restore a validated SQLite database from a safe AstraOS archive."""

    archive_path = Path(archive_path)
    db_path = Path(db_path)

    if not archive_path.is_file():
        raise FileNotFoundError(str(archive_path))

    db_path.parent.mkdir(parents=True, exist_ok=True)

    temp_db = db_path.with_name(db_path.name + ".restore_tmp")
    safety_copy = db_path.with_name(db_path.name + ".pre_restore.bak")

    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            names = archive.namelist()

            if names != ["astraos.db"]:
                raise ValueError(
                    "Backup archive must contain only astraos.db."
                )

            info = archive.getinfo("astraos.db")

            if info.file_size > 250 * 1024 * 1024:
                raise ValueError("Backup database is unexpectedly large.")

            with archive.open("astraos.db") as source:
                with open(temp_db, "wb") as destination:
                    shutil.copyfileobj(source, destination)

        check = None

        try:
            check = sqlite3.connect(str(temp_db))
            result = check.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if result != "ok":
                raise ValueError(
                    "Backup database failed SQLite integrity check."
                )

        finally:
            if check is not None:
                check.close()

        if db_path.exists():
            shutil.copy2(db_path, safety_copy)

        temp_db.replace(db_path)

        return db_path

    finally:
        temp_db.unlink(missing_ok=True)
