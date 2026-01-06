from client.src.client.state import ClientState
from client.src.client.watcher import start_watching
from client.src.client.utils import file_hash
from pathlib import Path
import requests

SERVER_URL = "http://127.0.0.1:8000/upload"

state = ClientState()

def on_file_changed(path: str):
    file_path = Path(path)

    if not file_path.exists() or not file_path.is_file():
        return

    h = file_hash(str(file_path))

    if state.has_uploaded(str(file_path), h):
        print(f"[SKIP] Already uploaded: {file_path.name}")
        return

    try:
        with open(file_path, "rb") as f:
            files = {"file": (file_path.name, f)}
            response = requests.post(SERVER_URL, files=files)
            if response.status_code == 200:
                print(f"[UPLOAD] {file_path.name} → {response.json()['status']}")
                state.mark_uploaded(str(file_path), h)
            else:
                print(f"[ERROR] Failed to upload {file_path.name}: {response.status_code}")
    except Exception as e:
        print(f"[ERROR] Exception while uploading {file_path.name}: {e}")

def start_client(watch_dir: Path):
    watch_dir.mkdir(parents=True, exist_ok=True)
    print("WATCH_DIR =", watch_dir)
    print(f"Watching: {watch_dir}")
    start_watching(str(watch_dir), on_file_changed)

