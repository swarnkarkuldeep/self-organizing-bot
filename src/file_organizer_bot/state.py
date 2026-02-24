from __future__ import annotations

import json
from pathlib import Path


class StateStore:
    def __init__(self, state_path: Path):
        self.state_path = state_path
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state = {
            "pending": [],
            "processed": {},
            "stats": {
                "files_organized": 0,
                "duplicates_resolved": 0,
                "errors": 0,
                "skipped": 0,
            },
        }
        self.load()

    def load(self) -> None:
        if not self.state_path.exists():
            return
        with self.state_path.open("r", encoding="utf-8") as fh:
            self.state = json.load(fh)

    def save(self) -> None:
        with self.state_path.open("w", encoding="utf-8") as fh:
            json.dump(self.state, fh, indent=2)

    def add_pending(self, path: str) -> None:
        if path not in self.state["pending"]:
            self.state["pending"].append(path)
            self.save()

    def clear_pending(self, path: str) -> None:
        if path in self.state["pending"]:
            self.state["pending"].remove(path)
            self.save()

    def mark_processed(self, path: str, signature: str) -> None:
        self.state["processed"][path] = signature
        self.save()

    def already_processed(self, path: str, signature: str) -> bool:
        return self.state["processed"].get(path) == signature

    def bump_stat(self, field: str, amount: int = 1) -> None:
        self.state["stats"][field] = self.state["stats"].get(field, 0) + amount
        self.save()
