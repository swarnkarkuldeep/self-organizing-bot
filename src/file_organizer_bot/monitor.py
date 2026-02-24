from __future__ import annotations

import logging
import time
from pathlib import Path

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from .organizer import FileOrganizer
from .state import StateStore


class OrganizerEventHandler(FileSystemEventHandler):
    def __init__(self, organizer: FileOrganizer):
        super().__init__()
        self.organizer = organizer

    def on_created(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self.organizer.organize(Path(event.src_path))

    def on_modified(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self.organizer.organize(Path(event.src_path))


class DirectoryMonitor:
    def __init__(self, watch_directory: Path, organizer: FileOrganizer, state: StateStore, logger: logging.Logger):
        self.watch_directory = watch_directory
        self.organizer = organizer
        self.state = state
        self.logger = logger
        self.observer = Observer()

    def start(self, poll_interval_seconds: int = 1) -> None:
        self.watch_directory.mkdir(parents=True, exist_ok=True)
        self._reconcile_state()

        event_handler = OrganizerEventHandler(self.organizer)
        self.observer.schedule(event_handler, str(self.watch_directory), recursive=True)
        self.observer.start()
        self.logger.info("Monitoring started for %s", self.watch_directory)

        try:
            while True:
                time.sleep(max(poll_interval_seconds, 1))
        except KeyboardInterrupt:
            self.logger.info("Stop signal received, shutting down monitor")
        finally:
            self.observer.stop()
            self.observer.join()

    def _reconcile_state(self) -> None:
        pending = list(self.state.state.get("pending", []))
        if pending:
            self.logger.info("Replaying %d pending files from previous run", len(pending))
        for item in pending:
            self.organizer.organize(Path(item))

        for path in self.watch_directory.rglob("*"):
            if path.is_file():
                self.organizer.organize(path)
