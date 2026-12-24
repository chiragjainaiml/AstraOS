from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

APP_NAME = "AstraOS"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "AI-powered Windows Productivity Application"

DATA_DIR = PROJECT_ROOT / "data"
LOG_DIR = PROJECT_ROOT / "logs"
BACKUP_DIR = PROJECT_ROOT / "backups"
ASSETS_DIR = PROJECT_ROOT / "assets"

DATABASE_PATH = DATA_DIR / "astraos.db"
LOG_FILE = LOG_DIR / "astraos.log"

DEFAULT_THEME = "dark"
SUPPORTED_THEMES = ("dark", "light")


def ensure_app_directories():
    """Create required application directories safely."""
    for directory in (DATA_DIR, LOG_DIR, BACKUP_DIR, ASSETS_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def get_app_info():
    """Return basic application information."""
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "description": APP_DESCRIPTION,
    }
