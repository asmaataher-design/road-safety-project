"""Gazetteer-based extraction of accident type, road, area and time of day."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import yaml

from road_safety.text import normalize_arabic

FIELDS = ("accident_types", "roads", "areas", "times_of_day")

_ARABIC_LETTERS = "\u0621-\u064A"
# Optional Arabic clitics: لل / و ف ب ك ل + ال
_PREFIX = r"(?:لل|[وفبكل]?(?:ال)?)"


def _compile(keywords: list[str]) -> re.Pattern[str]:
    """Match whole words only, allowing common Arabic prefixes."""
    alternatives = "|".join(re.escape(normalize_arabic(k)) for k in keywords)
    return re.compile(
        rf"(?<![{_ARABIC_LETTERS}]){_PREFIX}(?:{alternatives})ا?(?![{_ARABIC_LETTERS}])"
    )


@dataclass(frozen=True)
class Extraction:
    accident_types: tuple[str, ...] = ()
    roads: tuple[str, ...] = ()
    areas: tuple[str, ...] = ()
    times_of_day: tuple[str, ...] = ()


class EventExtractor:
    def __init__(self, gazetteer: dict[str, dict[str, list[str]]]) -> None:
        missing = set(FIELDS) - gazetteer.keys()
        if missing:
            raise ValueError(f"Gazetteer is missing sections: {sorted(missing)}")
        self._patterns = {
            field: {label: _compile(words) for label, words in gazetteer[field].items()}
            for field in FIELDS
        }

    @classmethod
    def from_yaml(cls, path: Path) -> EventExtractor:
        with path.open(encoding="utf-8") as file:
            return cls(yaml.safe_load(file))

    def extract(self, text: str) -> Extraction:
        normalized = normalize_arabic(text)
        return Extraction(
            **{field: self._find(normalized, pats) for field, pats in self._patterns.items()}
        )

    @staticmethod
    def _find(text: str, patterns: dict[str, re.Pattern[str]]) -> tuple[str, ...]:
        """Labels found in the text, ordered by first appearance."""
        hits = []
        for label, pattern in patterns.items():
            match = pattern.search(text)
            if match:
                hits.append((match.start(), label))
        return tuple(label for _, label in sorted(hits))

    def extract_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        """Return one row per article with primary values (null when not found)."""
        texts = df["title"] + " " + df["content"]
        results = [self.extract(text) for text in texts]

        def first(items: tuple[str, ...]) -> str | None:
            return items[0] if items else None

        out = df[["url", "title", "published_at"]].reset_index(drop=True)
        out["accident_type"] = [first(r.accident_types) for r in results]
        out["road"] = [first(r.roads) for r in results]
        out["area"] = [first(r.areas) for r in results]
        out["time_of_day"] = [first(r.times_of_day) for r in results]
        out["areas_all"] = [list(r.areas) for r in results]
        return out