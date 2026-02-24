from __future__ import annotations

from pathlib import Path

from .config import OrganizerConfig
from .logging_utils import build_logger
from .monitor import DirectoryMonitor
from .organizer import FileOrganizer
from .state import StateStore


class OrganizerService:
    def __init__(self, config_path: Path):
        self.config = OrganizerConfig.from_file(config_path)
        self.logger = build_logger(self.config.log_file)
        self.state = StateStore(self.config.state_file)
        self.organizer = FileOrganizer(self.config, self.logger, self.state)
        self.monitor = DirectoryMonitor(
            watch_directory=self.config.watch_directory,
            organizer=self.organizer,
            state=self.state,
            logger=self.logger,
        )

    def run(self) -> None:
        self.monitor.start(poll_interval_seconds=self.config.poll_interval_seconds)
