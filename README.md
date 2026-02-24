# Self-Healing File Organizer Bot

A production-oriented Python bot that monitors a directory in real time and automatically organizes files based on configurable rules (extension, size, date, and content keywords).

## Features

- Real-time monitoring via `watchdog`
- Rule-driven organization by file type, size, date, and content
- Automatic folder creation
- Duplicate filename handling with content-aware logic
- Robust logging of all operations
- Persistent state tracking for crash recovery and replay (`self-healing`)
- Modular architecture (config, monitor, organizer, rules, state, cli)
- Unit tests for core components
- CLI commands for bootstrap and runtime usage
- Basic statistics persisted in state (`files_organized`, `duplicates_resolved`, `errors`, `skipped`)

## Project Structure

```text
src/file_organizer_bot/
  cli.py
  config.py
  logging_utils.py
  models.py
  monitor.py
  organizer.py
  rules.py
  service.py
  state.py
tests/
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install -e .[dev]
```

## Quick Start

1. Generate a default config:

```bash
file-organizer-bot init --config config.json
```

2. Edit `config.json` to match your environment.

3. Start the organizer:

```bash
file-organizer-bot run --config config.json
```

## Configuration

The bot uses a JSON configuration file.

```json
{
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
      "condition": { "extensions": [".jpg", ".png"] },
      "destination": "images/{year}-{month}"
    },
    {
      "name": "Large files",
      "condition": { "min_size_mb": 100 },
      "destination": "large_files"
    },
    {
      "name": "Keyword rule",
      "condition": { "contains_keywords": ["invoice"] },
      "destination": "finance"
    },
    {
      "name": "Fallback",
      "condition": { "any": true },
      "destination": "misc/{extension}"
    }
  ]
}
```

## Self-Healing Design

- Every file being processed is added to `pending` in the state file.
- After successful processing, entries are removed from `pending` and recorded in `processed`.
- On startup, pending files are replayed first.
- Then a full scan reconciles any files that may have been missed while the process was down.

## Running Tests

```bash
pytest
```

## Packaging as Executable (Optional)

You can package this project with tools such as PyInstaller:

```bash
pyinstaller -F -n file-organizer-bot src/file_organizer_bot/cli.py
```

## Operational Notes

- Ensure the process has read/write permissions on watch and destination folders.
- Logs include all major actions, errors, and duplicate handling events.
- State and logs should be stored on durable disk for best recovery behavior.
