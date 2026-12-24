# Installation Guide

## Windows release installation

1. Open the [v1.0.0 release page](https://github.com/chiragjainaiml/AstraOS/releases/tag/v1.0.0).
2. Download `AstraOS_v1.0.0_Optimized.zip`.
3. Extract the ZIP into a folder.
4. Open the extracted `AstraOS` folder.
5. Run `AstraOS.exe`.

If Windows displays a security warning, verify that you downloaded the package from the official repository before deciding whether to run it.

## Development installation

Requirements:
- Windows
- Python 3.11
- Git

Commands:

```powershell
git clone https://github.com/chiragjainaiml/AstraOS.git
cd AstraOS
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

For troubleshooting, check that the virtual environment is activated and that dependencies installed successfully.
