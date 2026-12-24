# AstraOS

AstraOS is a Python and PySide6 based Windows desktop productivity application.

## Modules
- Dashboard
- Smart File Manager
- Task Manager
- App Launcher
- System Monitor
- Advanced System Monitor
- Automation Center
- AI Assistant
- Settings
- Backup and Restore

## Requirements for development
- Python 3.11+
- PySide6
- psutil
- pytest

## Run from source

Activate the virtual environment and run:

    python main.py

## Run tests

    python -m pytest tests -v

## Windows executable

The packaged application is located in:

    dist/AstraOS/AstraOS.exe

Run AstraOS.exe to launch the desktop application.

## AI Assistant

Online AI requires your own valid API configuration.
Without it, the assistant uses its available offline functionality.
Never put API keys directly into source code.

## Safety

Review file-operation previews before confirming actions.
Keep backups of important files and databases.
