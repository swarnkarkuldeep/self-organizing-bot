from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class OrganizationStats:
    files_organized: int = 0
    duplicates_resolved: int = 0
    errors: int = 0
    skipped: int = 0

    def as_dict(self) -> dict[str, int]:
        return {
            "files_organized": self.files_organized,
            "duplicates_resolved": self.duplicates_resolved,
            "errors": self.errors,
            "skipped": self.skipped,
        }


@dataclass(slots=True)
class FileContext:
    source_path: Path
    filename: str
    extension: str
    size_bytes: int
    year: str
    month: str
    content_keywords: set[str] = field(default_factory=set)


@dataclass(slots=True)
class Rule:
    name: str
    condition: dict[str, Any]
    destination: str
