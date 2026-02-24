from __future__ import annotations

import hashlib
import logging
import shutil
from datetime import datetime
from pathlib import Path

from .config import OrganizerConfig
from .models import FileContext
from .rules import RuleEngine
from .state import StateStore


class FileOrganizer:
    def __init__(self, config: OrganizerConfig, logger: logging.Logger, state: StateStore):
        self.config = config
        self.logger = logger
        self.state = state
        self.rule_engine = RuleEngine(config.rules)

    def organize(self, source_file: Path) -> None:
        if not source_file.exists() or source_file.is_dir():
            return

        try:
            signature = self._signature(source_file)
            source_key = str(source_file.resolve())
            if self.state.already_processed(source_key, signature):
                self.state.bump_stat("skipped")
                return

            self.state.add_pending(source_key)
            context = self._build_context(source_file)
            destination_subfolder = self.rule_engine.match_destination(context)
            destination_dir = self.config.destination_directory / destination_subfolder
            destination_dir.mkdir(parents=True, exist_ok=True)

            destination_file = self._resolve_duplicate(source_file, destination_dir / source_file.name)
            shutil.move(str(source_file), str(destination_file))

            self.state.mark_processed(str(destination_file.resolve()), signature)
            self.state.bump_stat("files_organized")
            self.logger.info("Organized: %s -> %s", source_file, destination_file)
        except PermissionError as exc:
            self.state.bump_stat("errors")
            self.logger.error("Permission denied for %s: %s", source_file, exc)
        except OSError as exc:
            self.state.bump_stat("errors")
            self.logger.error("Failed to process potentially corrupted file %s: %s", source_file, exc)
        finally:
            self.state.clear_pending(str(source_file.resolve()))

    def _build_context(self, source_file: Path) -> FileContext:
        stat = source_file.stat()
        modified = datetime.fromtimestamp(stat.st_mtime)
        return FileContext(
            source_path=source_file,
            filename=source_file.name,
            extension=source_file.suffix.lower(),
            size_bytes=stat.st_size,
            year=str(modified.year),
            month=f"{modified.month:02d}",
            content_keywords=self._extract_keywords(source_file),
        )

    def _extract_keywords(self, path: Path) -> set[str]:
        keywords: set[str] = set()
        try:
            with path.open("rb") as fh:
                raw = fh.read(self.config.content_scan_bytes)
            text = raw.decode("utf-8", errors="ignore").lower()
            for token in text.replace("\n", " ").split(" "):
                token = token.strip(".,:;!?()[]{}\"'\t\r")
                if len(token) >= 4:
                    keywords.add(token)
        except OSError:
            return set()
        return keywords

    def _resolve_duplicate(self, source_file: Path, destination: Path) -> Path:
        if not destination.exists():
            return destination

        if self._hash_file(source_file) == self._hash_file(destination):
            duplicate_dir = self.config.destination_directory / self.config.duplicate_directory
            duplicate_dir.mkdir(parents=True, exist_ok=True)
            destination = duplicate_dir / destination.name

        stem = destination.stem
        suffix = destination.suffix
        counter = 1
        candidate = destination
        while candidate.exists():
            candidate = destination.with_name(f"{stem} ({counter}){suffix}")
            counter += 1

        self.state.bump_stat("duplicates_resolved")
        self.logger.info("Resolved duplicate for %s -> %s", source_file, candidate)
        return candidate

    def _hash_file(self, path: Path) -> str:
        sha = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(8192), b""):
                sha.update(chunk)
        return sha.hexdigest()

    def _signature(self, path: Path) -> str:
        stat = path.stat()
        return f"{stat.st_size}:{int(stat.st_mtime)}"
