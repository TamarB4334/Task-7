import hashlib
from pathlib import Path

def file_hash(path: str) -> str:
    h = hashlib.sha256()
    file_path = Path(path)

    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)

    return h.hexdigest()