from fastapi import FastAPI, UploadFile, File
from pathlib import Path
import json
import hashlib
import time

app = FastAPI()

# -----------------------------
# הגדרות נתיבים
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "server_data"
ASSETS_DIR = DATA_DIR / "assets"
METADATA_PATH = DATA_DIR / "metadata.json"


# -----------------------------
# טעינה ושמירה של מטא־דאטה
# -----------------------------
def load_metadata() -> dict:
    """טוען מטא־דאטה מהדיסק."""
    if METADATA_PATH.exists():
        try:
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"files": {}}
    return {"files": {}}


def save_metadata(metadata: dict) -> None:
    """שומר מטא־דאטה לדיסק."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)


# -----------------------------
# חישוב hash לקובץ
# -----------------------------
async def compute_file_hash(upload_file: UploadFile) -> str:
    """מחשב hash (SHA256) לתוכן הקובץ."""
    h = hashlib.sha256()
    await upload_file.seek(0)

    while True:
        chunk = await upload_file.read(8192)
        if not chunk:
            break
        h.update(chunk)

    await upload_file.seek(0)
    return h.hexdigest()


# -----------------------------
# שמירת קובץ לדיסק
# -----------------------------
async def save_file(upload_file: UploadFile, file_hash: str) -> Path:
    """שומר את הקובץ לדיסק לפי ה-hash שלו."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    suffix = Path(upload_file.filename).suffix  # מחלץ את הסיומת (.pdf, .png וכו')
    dest_path = ASSETS_DIR / f"{file_hash}{suffix}"


    with open(dest_path, "wb") as out_file:
        while True:
            chunk = await upload_file.read(8192)
            if not chunk:
                break
            out_file.write(chunk)

    await upload_file.seek(0)
    return dest_path


# -----------------------------
# POST /upload — העלאת קובץ
# -----------------------------
@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    # 1. מחשבים hash
    file_hash = await compute_file_hash(file)

    # 2. טוענים מטא־דאטה
    metadata = load_metadata()

    # 3. בדיקה אם כבר קיים
    if file_hash in metadata["files"]:
        return {
            "status": "already_exists",
            "hash": file_hash,
            "info": metadata["files"][file_hash],
        }

    # 4. שמירת קובץ חדש
    saved_path = await save_file(file, file_hash)

    # 5. עדכון מטא־דאטה
    metadata["files"][file_hash] = {
        "original_filename": file.filename,
        "stored_path": str(saved_path),
        "size": saved_path.stat().st_size,
        "uploaded_at": time.time(),
    }
    save_metadata(metadata)

    return {
        "status": "uploaded",
        "hash": file_hash,
        "info": metadata["files"][file_hash],
    }


# -----------------------------
# GET /files — רשימת כל הקבצים
# -----------------------------
@app.get("/files")
def list_files():
    """מחזיר רשימה של קבצים עם פרטי מטא־דאטה"""
    metadata = load_metadata()
    return [
        {
            "hash": h,
            "filename": info["original_filename"],
            "size": info["size"],
            "uploaded_at": info["uploaded_at"],
            "stored_path": info["stored_path"],
        }
        for h, info in metadata["files"].items()
    ]