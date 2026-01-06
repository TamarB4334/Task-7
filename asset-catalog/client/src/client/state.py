import json
from pathlib import Path

class ClientState:
    def __init__(self):
        
        home = Path.home()

        self.data_dir = home / ".local" / "share" / "asset-catalog"
        self.config_dir = home / ".config" / "asset-catalog"
        self.cache_dir = home / ".cache" / "asset-catalog"

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.state_path = self.data_dir / "state.json"

        self.data = {"uploaded_files": {}}

        self._load()

    def _load(self):
        
        if self.state_path.exists():
            try:
                with open(self.state_path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
            except Exception:
                self.data = {"uploaded_files": {}}

    def save(self):
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    def has_uploaded(self, file_path: str, file_hash: str) -> bool:
        return self.data["uploaded_files"].get(file_path) == file_hash

    def mark_uploaded(self, file_path: str, file_hash: str):
        self.data["uploaded_files"][file_path] = file_hash
        self.save()