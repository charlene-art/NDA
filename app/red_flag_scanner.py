from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Any

import yaml


@dataclass(frozen=True)
class RedFlagRule:
    rule_id: str
    description: str
    pattern: str


@dataclass(frozen=True)
class RedFlagMatch:
    rule_id: str
    description: str
    snippet: str


def load_rules(path: Path) -> list[RedFlagRule]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    rules_raw: list[dict[str, Any]] = data.get("rules", [])

    parsed: list[RedFlagRule] = []
    for item in rules_raw:
        parsed.append(
            RedFlagRule(
                rule_id=item["id"],
                description=item["description"],
                pattern=item["pattern"],
            )
        )
    return parsed


def scan_for_red_flags(text: str, rules: list[RedFlagRule]) -> list[RedFlagMatch]:
    matches: list[RedFlagMatch] = []
    for rule in rules:
        compiled = re.compile(rule.pattern, re.IGNORECASE | re.MULTILINE)
        found = compiled.search(text)
        if not found:
            continue

        start = max(0, found.start() - 60)
        end = min(len(text), found.end() + 60)
        snippet = text[start:end].replace("\n", " ").strip()
        matches.append(
            RedFlagMatch(
                rule_id=rule.rule_id,
                description=rule.description,
                snippet=snippet,
            )
        )

    return matches
