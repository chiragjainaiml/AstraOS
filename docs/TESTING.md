# Testing Guide

AstraOS uses pytest for automated testing.

## Run the test suite

```powershell
.\.venv\Scripts\python.exe -m pytest -q --import-mode=importlib .\tests
```

The importlib mode avoids duplicate test-module import conflicts in repositories containing backup folders.

## Verified v1.0.0 result

- Automated tests: 38 passed.
- PyInstaller optimized build: completed.
- Release ZIP: contains the application executable.
- Manual smoke test: application opened and the user reported that all main modules worked.

Passing automated tests does not replace testing on every supported Windows configuration.
