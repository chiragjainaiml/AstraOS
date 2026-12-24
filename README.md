# AstraOS

**A Windows desktop productivity workspace built with Python and PySide6.**

AstraOS brings everyday productivity tools and system information together in one desktop application.

## Features

- Dashboard and system overview
- AI Assistant interface
- Smart File Manager
- Task Manager
- App Launcher
- System Monitor
- Automation Center
- Settings

## Download

Get the Windows release from the [AstraOS v1.0.0 GitHub Release](https://github.com/chiragjainaiml/AstraOS/releases/tag/v1.0.0).

Download: [AstraOS optimized Windows ZIP](https://github.com/chiragjainaiml/AstraOS/releases/download/v1.0.0/AstraOS_v1.0.0_Optimized.zip)

Extract the ZIP and launch `AstraOS.exe`.

## Technology

- Python 3.11
- PySide6 / Qt
- SQLite
- psutil
- PyInstaller
- pytest

## Run from source

1. Install Python 3.11.
2. Clone this repository.
3. Create and activate a virtual environment.
4. Install dependencies from `requirements.txt`.
5. Run `python main.py`.

Example PowerShell commands:

```powershell
git clone https://github.com/chiragjainaiml/AstraOS.git
cd AstraOS
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Tests

Run:

```powershell
python -m pytest -q --import-mode=importlib tests
```

The v1.0.0 release was verified with 38 passing automated tests.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Installation](docs/INSTALLATION.md)
- [Testing](docs/TESTING.md)
- [Release notes](docs/RELEASE_NOTES_v1.0.0.md)

## Project status

The v1.0.0 Windows release is published. The optimized release package and application launch were verified.

## License

No open-source license has been declared yet. All rights remain with the project owner unless a license is added.
