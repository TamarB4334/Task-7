from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import time


class DirectoryWatcher(FileSystemEventHandler):
    def __init__(self, directory, on_file_changed):
        self.directory = Path(directory)
        self.on_file_changed = on_file_changed

    def on_created(self, event):
        print("EVENT CREATED:", event.src_path)
        if not event.is_directory:
            time.sleep(0.3)
            try:
                self.on_file_changed(event.src_path)
            except Exception:
                pass

    def on_modified(self, event):
        if not event.is_directory:
            time.sleep(0.3)
            try:
                self.on_file_changed(event.src_path)
            except Exception:
                pass


def start_watching(directory, on_file_changed):
    event_handler = DirectoryWatcher(directory, on_file_changed)
    observer = Observer()
    observer.schedule(event_handler, directory, recursive=False)
    observer.start()

    print(f"Watching directory: {directory}")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()