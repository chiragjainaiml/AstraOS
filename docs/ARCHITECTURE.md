# AstraOS Architecture

## Overview

AstraOS is a modular Windows desktop application.

## High-level structure

```text
User
 |
 v
PySide6 Desktop Interface
 |
 +-- Dashboard
 +-- AI Assistant
 +-- File Manager
 +-- Task Manager
 +-- App Launcher
 +-- System Monitor
 +-- Automation Center
 +-- Settings
 |
 v
Application Logic
 |
 +-- SQLite persistence
 +-- Operating-system utilities
 +-- psutil system information
 |
 v
Windows Operating System
```

## Main technology choices

- **Python:** application implementation.
- **PySide6:** desktop interface and Qt widgets.
- **SQLite:** local relational data storage.
- **psutil:** system and process information.
- **PyInstaller:** Windows executable packaging.
- **pytest:** automated testing.

## Design principles

- Separate application modules by responsibility.
- Keep local data management independent of the UI where practical.
- Verify changes with automated tests.
- Package the application separately from the development environment.

This is a high-level architecture overview, not a claim that every module has an independent service or process.
