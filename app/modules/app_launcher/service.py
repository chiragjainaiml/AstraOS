from pathlib import Path
import os

def discover_shortcuts():
    roots = [
        Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
        Path(os.environ.get("ProgramData", "")) / "Microsoft/Windows/Start Menu/Programs"
    ]
    found = []
    seen = set()
    for root in roots:
        if not root.is_dir(): continue
        for p in root.rglob("*.lnk"):
            key = str(p).casefold()
            if key not in seen:
                seen.add(key); found.append({"name": p.stem, "path": str(p)})
    return sorted(found, key=lambda x: x["name"].casefold())

def launch_shortcut(shortcut_path, approved_paths):
    target = Path(shortcut_path).resolve()
    approved = {str(Path(p).resolve()).casefold() for p in approved_paths}
    if str(target).casefold() not in approved:
        raise PermissionError("This shortcut is not in the approved application list.")
    if not target.is_file() or target.suffix.lower() != ".lnk":
        raise ValueError("Only discovered Windows shortcuts can be launched.")
    os.startfile(str(target))
    return True
