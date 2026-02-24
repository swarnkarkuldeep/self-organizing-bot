from pathlib import Path

from file_organizer_bot.config import OrganizerConfig
from file_organizer_bot.logging_utils import build_logger
from file_organizer_bot.organizer import FileOrganizer
from file_organizer_bot.state import StateStore


def _config(tmp_path: Path) -> OrganizerConfig:
    return OrganizerConfig(
        watch_directory=tmp_path / "watch",
        destination_directory=tmp_path / "dest",
        log_file=tmp_path / "log" / "organizer.log",
        state_file=tmp_path / "state" / "state.json",
        poll_interval_seconds=1,
        duplicate_directory="duplicates",
        content_scan_bytes=512,
        rules=[{"name": "all", "condition": {"any": True}, "destination": "misc/{extension}"}],
    )


def test_organizer_moves_file_and_resolves_duplicate(tmp_path: Path):
    cfg = _config(tmp_path)
    cfg.watch_directory.mkdir(parents=True)
    logger = build_logger(cfg.log_file)
    state = StateStore(cfg.state_file)
    organizer = FileOrganizer(cfg, logger, state)

    first = cfg.watch_directory / "doc.txt"
    second = cfg.watch_directory / "doc.txt.copy"

    first.write_text("alpha", encoding="utf-8")
    second.write_text("alpha", encoding="utf-8")

    organizer.organize(first)
    renamed = cfg.watch_directory / "doc.txt"
    second.rename(renamed)
    organizer.organize(renamed)

    assert (cfg.destination_directory / "misc/txt/doc.txt").exists()
    assert any((cfg.destination_directory / "duplicates").glob("doc*.txt"))
    assert state.state["stats"]["duplicates_resolved"] >= 1
