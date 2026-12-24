from pathlib import Path
import hashlib
import shutil

def list_directory(folder):
    path = Path(folder).expanduser().resolve()
    if not path.exists() or not path.is_dir():
        raise ValueError("Folder does not exist or is not a directory.")
    items = []
    for p in path.iterdir():
        try:
            items.append({
                "name": p.name,
                "path": str(p),
                "type": "folder" if p.is_dir() else classify_file(p),
                "is_dir": p.is_dir(),
                "size": p.stat().st_size if p.is_file() else 0
            })
        except OSError:
            continue
    return sorted(items, key=lambda x: (not x["is_dir"], x["name"].lower()))

def classify_file(path):
    ext = Path(path).suffix.lower()
    groups = {
        "Images": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg"},
        "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
        "Audio": {".mp3", ".wav", ".aac", ".flac", ".m4a"},
        "Documents": {".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx"},
        "Code": {".py", ".js", ".ts", ".html", ".css", ".cpp", ".c", ".java", ".json"},
        "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"}
    }
    for category, extensions in groups.items():
        if ext in extensions:
            return category
    return "Other"

def search_files(folder, query):
    if not str(query).strip():
        return []
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("Search folder does not exist.")
    matches = []
    for p in root.rglob("*"):
        try:
            if query.casefold() in p.name.casefold():
                matches.append(str(p))
        except (OSError, PermissionError):
            continue
    return matches

def find_duplicates(folder):
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("Folder does not exist.")
    by_size, groups = {}, []
    for p in root.rglob("*"):
        try:
            if p.is_file():
                by_size.setdefault(p.stat().st_size, []).append(p)
        except OSError:
            continue
    for paths in by_size.values():
        if len(paths) < 2:
            continue
        hashes = {}
        for p in paths:
            try:
                digest = hashlib.sha256(p.read_bytes()).hexdigest()
                hashes.setdefault(digest, []).append(str(p))
            except OSError:
                continue
        groups.extend(group for group in hashes.values() if len(group) > 1)
    return groups

def preview_move(source, destination):
    src, dst = Path(source).expanduser().resolve(), Path(destination).expanduser().resolve()
    if not src.exists():
        raise ValueError("Source does not exist.")
    if dst.exists():
        raise FileExistsError("Destination already exists; refusing to overwrite.")
    return {"source": str(src), "destination": str(dst), "ready": True}

def move_item(source, destination, confirm=False):
    plan = preview_move(source, destination)
    if not confirm:
        return {"moved": False, "preview": plan}
    dst = Path(plan["destination"])
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(plan["source"], str(dst))
    return {"moved": True, "destination": str(dst)}

def rename_item(source, new_name, confirm=False):
    src = Path(source).expanduser().resolve()
    if not src.exists():
        raise ValueError("Source does not exist.")
    if not new_name or Path(new_name).name != new_name or new_name in {".", ".."}:
        raise ValueError("Enter a valid file or folder name.")
    dst = src.with_name(new_name)
    if dst.exists():
        raise FileExistsError("Target already exists; refusing to overwrite.")
    if not confirm:
        return {"renamed": False, "source": str(src), "destination": str(dst)}
    src.rename(dst)
    return {"renamed": True, "destination": str(dst)}
