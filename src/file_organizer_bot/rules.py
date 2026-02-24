from __future__ import annotations

from pathlib import Path

from .models import FileContext


class RuleEngine:
    def __init__(self, rules: list[dict]):
        self.rules = rules

    def match_destination(self, context: FileContext) -> str:
        for rule in self.rules:
            if self._matches(rule.get("condition", {}), context):
                return self._render(rule["destination"], context)
        return self._render("misc/{extension}", context)

    def _matches(self, condition: dict, context: FileContext) -> bool:
        if condition.get("any"):
            return True

        extensions = {e.lower() for e in condition.get("extensions", [])}
        if extensions and context.extension.lower() not in extensions:
            return False

        min_size_mb = condition.get("min_size_mb")
        if min_size_mb is not None:
            if context.size_bytes < int(min_size_mb * 1024 * 1024):
                return False

        max_size_mb = condition.get("max_size_mb")
        if max_size_mb is not None:
            if context.size_bytes > int(max_size_mb * 1024 * 1024):
                return False

        keywords = {k.lower() for k in condition.get("contains_keywords", [])}
        if keywords and not keywords.intersection(context.content_keywords):
            return False

        return True

    def _render(self, template: str, context: FileContext) -> str:
        ext = context.extension[1:] if context.extension.startswith(".") else context.extension
        ext = ext or "no_extension"
        return template.format(
            year=context.year,
            month=context.month,
            extension=ext,
            filename=Path(context.filename).stem,
        )
