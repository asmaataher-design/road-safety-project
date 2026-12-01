"""Entry point: bronze JSON -> clean + extracted Parquet (silver) + quarantine."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import pandas as pd

from road_safety.cleaning import clean_news
from road_safety.config import DATA_DIR, GAZETTEER_PATH, QUARANTINE_DIR, SILVER_DIR
from road_safety.extraction import EventExtractor
from road_safety.logging_config import setup_logging

logger = logging.getLogger(__name__)


def run(input_path: Path) -> None:
    raw = pd.read_json(input_path, convert_dates=False)
    logger.info("Loaded %d raw rows from %s", len(raw), input_path)

    clean, rejected = clean_news(raw)
    logger.info("Clean rows: %d | Rejected rows: %d", len(clean), len(rejected))
    if not rejected.empty:
        logger.warning("Rejection reasons: %s", rejected["reject_reason"].value_counts().to_dict())

    extractor = EventExtractor.from_yaml(GAZETTEER_PATH)
    events = extractor.extract_frame(clean)
    unresolved = int(events["accident_type"].isna().sum())
    logger.info("Articles without a detected accident type: %d / %d", unresolved, len(events))

    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)
    events.to_parquet(SILVER_DIR / "accidents.parquet", index=False)
    rejected.to_parquet(QUARANTINE_DIR / "news_rejected.parquet", index=False)
    logger.info("Wrote outputs to %s and %s", SILVER_DIR, QUARANTINE_DIR)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the news cleaning + extraction pipeline.")
    parser.add_argument(
        "--input", type=Path, default=DATA_DIR / "bronze" / "raw_news.json", help="Raw JSON file"
    )
    args = parser.parse_args()
    setup_logging()
    run(args.input)


if __name__ == "__main__":
    main()