"""Bronze -> Silver cleaning with a quarantine for invalid rows."""

from __future__ import annotations

import logging
import re
from html import unescape

import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {"title", "content", "url", "published_at"}

_TAGS = re.compile(r"<[^>]+>")
_SPACES = re.compile(r"\s+")

# (reason, rule). The first matching rule decides the rejection reason.
_REJECT_RULES = (
    ("missing_title", lambda d: d["title"] == ""),
    ("missing_content", lambda d: d["content"] == ""),
    ("invalid_date", lambda d: d["published_at"].isna()),
)


def clean_text(value: object) -> str:
    """Remove HTML tags/entities and collapse whitespace. Nulls become ''."""
    if value is None or pd.isna(value):
        return ""
    text = unescape(str(value))
    text = _TAGS.sub(" ", text)
    return _SPACES.sub(" ", text).strip()


def clean_news(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (clean_rows, rejected_rows). Rejected rows carry a reject_reason."""
    missing = REQUIRED_COLUMNS - set(raw.columns)
    if missing:
        raise ValueError(f"Input is missing required columns: {sorted(missing)}")

    df = raw.drop_duplicates(subset="url", keep="first").copy()
    logger.info("Dropped %d duplicate rows", len(raw) - len(df))

    df["title"] = df["title"].map(clean_text)
    df["content"] = df["content"].map(clean_text)
    df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce", format="mixed")

    df["reject_reason"] = pd.Series(pd.NA, index=df.index, dtype="string")
    for reason, rule in _REJECT_RULES:
        mask = df["reject_reason"].isna() & rule(df)
        df.loc[mask, "reject_reason"] = reason

    rejected_mask = df["reject_reason"].notna()
    clean = df.loc[~rejected_mask].drop(columns="reject_reason").reset_index(drop=True)
    rejected = df.loc[rejected_mask].reset_index(drop=True)
    return clean, rejected