from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class OrganizerConfig:
    watch_directory: Path
    destination_directory: Path
    log_file: Path
    state_file: Path
    poll_interval_seconds: int
    duplicate_directory: str
    content_scan_bytes: int
    rules: list[dict]

    @classmethod
    def from_file(cls, config_path: Path) -> "OrganizerConfig":
        with config_path.open("r", encoding="utf-8") as fh:
            raw = json.load(fh)

        watch = Path(raw["watch_directory"]).expanduser().resolve()
        destination = Path(raw.get("destination_directory", raw["watch_directory"]))
        destination = destination.expanduser().resolve()
        log_file = Path(raw.get("log_file", "./organizer.log")).expanduser().resolve()
        state_file = Path(raw.get("state_file", "./organizer_state.json")).expanduser().resolve()

        return cls(
            watch_directory=watch,
            destination_directory=destination,
            log_file=log_file,
            state_file=state_file,
            poll_interval_seconds=int(raw.get("poll_interval_seconds", 1)),
            duplicate_directory=raw.get("duplicate_directory", "duplicates"),
            content_scan_bytes=int(raw.get("content_scan_bytes", 4096)),
            rules=raw.get("rules", []),
        )


def create_default_config(config_path: Path) -> None:
    template = {
        "watch_directory": "./watched",
        "destination_directory": "./organized",
        "log_file": "./logs/organizer.log",
        "state_file": "./state/organizer_state.json",
        "poll_interval_seconds": 1,
        "duplicate_directory": "duplicates",
        "content_scan_bytes": 4096,
        "rules": [
            {
                "name": "Images by month",
                "condition": {"extensions": [".jpg", ".jpeg", ".png", ".gif"]},
                "destination": "images/{year}-{month}",
            },
            {
                "name": "Large files",
                "condition": {"min_size_mb": 100},
                "destination": "large_files",
            },
            {
                "name": "Invoices by content keyword",
                "condition": {"contains_keywords": ["invoice", "receipt"]},
                "destination": "finance",
            },
            {
                "name": "Default by extension",
                "condition": {"any": True},
                "destination": "misc/{extension}",
            },
        ],
    }
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with config_path.open("w", encoding="utf-8") as fh:
        json.dump(template, fh, indent=2)
