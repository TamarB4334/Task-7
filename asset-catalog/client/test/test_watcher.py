import time
from pathlib import Path
from watchdog.events import FileCreatedEvent, FileModifiedEvent
from client.src.client.watcher import DirectoryWatcher


def test_on_created_triggers_callback(tmp_path):
    events = []

    def cb(path):
        events.append(path)

    watcher = DirectoryWatcher(tmp_path, cb)

    file = tmp_path / "a.txt"
    file.write_text("hello")

    event = FileCreatedEvent(str(file))
    watcher.on_created(event)

    assert str(file) in events


def test_on_modified_triggers_callback(tmp_path):
    events = []

    def cb(path):
        events.append(path)

    watcher = DirectoryWatcher(tmp_path, cb)

    file = tmp_path / "a.txt"
    file.write_text("hello")

    event = FileModifiedEvent(str(file))
    watcher.on_modified(event)

    assert str(file) in events


def test_on_created_ignores_directories(tmp_path):
    events = []

    def cb(path):
        events.append(path)

    watcher = DirectoryWatcher(tmp_path, cb)

    d = tmp_path / "subdir"
    d.mkdir()

    event = FileCreatedEvent(str(d))
    event.is_directory = True

    watcher.on_created(event)

    assert events == []


def test_on_modified_ignores_directories(tmp_path):
    events = []

    def cb(path):
        events.append(path)

    watcher = DirectoryWatcher(tmp_path, cb)

    d = tmp_path / "subdir"
    d.mkdir()

    event = FileModifiedEvent(str(d))
    event.is_directory = True

    watcher.on_modified(event)

    assert events == []


def test_callback_error_does_not_stop_execution(tmp_path):
    calls = []

    def cb(path):
        calls.append(path)
        raise RuntimeError("boom")

    watcher = DirectoryWatcher(tmp_path, cb)

    file = tmp_path / "a.txt"
    file.write_text("hello")

    event = FileCreatedEvent(str(file))
    watcher.on_created(event)

    assert str(file) in calls