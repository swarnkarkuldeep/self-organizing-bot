from __future__ import annotations

import argparse
from pathlib import Path

from .config import create_default_config
from .service import OrganizerService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Self-Healing File Organizer Bot")
    sub = parser.add_subparsers(dest="command", required=True)

    init_cmd = sub.add_parser("init", help="Create a default config file")
    init_cmd.add_argument("--config", default="config.json", help="Path to write config")

    run_cmd = sub.add_parser("run", help="Run the organizer")
    run_cmd.add_argument("--config", default="config.json", help="Path to config file")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    config_path = Path(args.config)
    if args.command == "init":
        create_default_config(config_path)
        print(f"Default config created at {config_path}")
        return

    service = OrganizerService(config_path)
    service.run()


if __name__ == "__main__":
    main()
