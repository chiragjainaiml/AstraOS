from pathlib import Path
import shutil
from app.services.activity_service import add_activity

CATEGORIES = {
".jpg":"Images",".jpeg":"Images",".png":"Images",".gif":"Images",".webp":"Images",
".pdf":"Documents",".doc":"Documents",".docx":"Documents",".txt":"Documents",".pptx":"Documents",".xlsx":"Documents",".csv":"Documents",
".mp4":"Videos",".mkv":"Videos",".mov":"Videos",".avi":"Videos",
".mp3":"Audio",".wav":"Audio",".flac":"Audio",".m4a":"Audio",
".zip":"Archives",".7z":"Archives",".rar":"Archives",
".py":"Code",".js":"Code",".html":"Code",".css":"Code",".java":"Code",".cpp":"Code",".c":"Code",".json":"Code",
}

def build_organization_plan(folder):
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("Selected path must be an existing folder.")
    plan = []
    for src in sorted(root.iterdir(), key=lambda p:p.name.lower()):
        if src.is_file() and not src.is_symlink():
            category = CATEGORIES.get(src.suffix.lower(), "Others")
            dst = root/category/src.name
            plan.append({"source":str(src), "destination":str(dst), "category":category,
                         "status":"conflict" if dst.exists() else "ready"})
    return plan

def execute_organization_plan(plan, confirm=False, db_path=None):
    if confirm is not True:
        raise PermissionError("Explicit confirmation is required before moving files.")
    moved, skipped = [], []
    for item in plan:
        src, dst = Path(item["source"]).resolve(), Path(item["destination"]).resolve()
        if not src.is_file():
            skipped.append({"source":str(src),"reason":"Source no longer exists"}); continue
        if dst.exists():
            skipped.append({"source":str(src),"reason":"Destination already exists"}); continue
        try:
            dst.relative_to(src.parent.resolve())
        except ValueError:
            skipped.append({"source":str(src),"reason":"Destination outside selected folder"}); continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.move(str(src), str(dst)); moved.append({"source":str(src),"destination":str(dst)})
        except OSError as exc:
            skipped.append({"source":str(src),"reason":str(exc)})
    if db_path is None:
        add_activity("Automation", f"File Organizer moved {len(moved)} file(s); skipped {len(skipped)}.")
    else:
        add_activity("Automation", f"File Organizer moved {len(moved)} file(s); skipped {len(skipped)}.", db_path=db_path)
    return {"moved":moved, "skipped":skipped}
