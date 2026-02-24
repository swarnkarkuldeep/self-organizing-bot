from pathlib import Path

from file_organizer_bot.models import FileContext
from file_organizer_bot.rules import RuleEngine


def test_rule_engine_matches_extension_rule_first():
    engine = RuleEngine(
        [
            {"condition": {"extensions": [".txt"]}, "destination": "texts/{year}"},
            {"condition": {"any": True}, "destination": "misc/{extension}"},
        ]
    )
    context = FileContext(
        source_path=Path("sample.txt"),
        filename="sample.txt",
        extension=".txt",
        size_bytes=1024,
        year="2026",
        month="02",
        content_keywords={"invoice"},
    )

    assert engine.match_destination(context) == "texts/2026"
