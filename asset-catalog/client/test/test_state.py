import json
from pathlib import Path
from client.src.client.state import ClientState


def test_state_initialization(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    state = ClientState()
    expected_path = tmp_path / ".local" / "share" / "asset-catalog" / "state.json"
    state.save()
    assert expected_path.exists()


def test_mark_and_check_uploaded(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    state = ClientState()
    file_path = "/tmp/example.txt"
    file_hash = "ABC123"
    assert not state.has_uploaded(file_path, file_hash)
    state.mark_uploaded(file_path, file_hash)
    assert state.has_uploaded(file_path, file_hash)


def test_state_persists_between_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    file_path = "/tmp/example.txt"
    file_hash = "XYZ999"
    state1 = ClientState()
    state1.mark_uploaded(file_path, file_hash)
    state2 = ClientState()
    assert state2.has_uploaded(file_path, file_hash)


def test_state_handles_corrupted_file(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    state_dir = tmp_path / ".local" / "share" / "asset-catalog"
    state_dir.mkdir(parents=True, exist_ok=True)
    state_file = state_dir / "state.json"
    state_file.write_text("{ invalid json ")
    state = ClientState()
    assert state.data == {"uploaded_files": {}}