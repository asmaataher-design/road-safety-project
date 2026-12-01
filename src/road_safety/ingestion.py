"""Fetch RSS feeds and land the raw items, untouched, in the bronze layer."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from xml.etree.ElementTree import Element, ParseError

import requests
import yaml
from defusedxml import DefusedXmlException
from defusedxml import ElementTree as SafeET
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from road_safety.config import BRONZE_DIR, SOURCES_PATH
from road_safety.logging_config import setup_logging

logger = logging.getLogger(__name__)

USER_AGENT = "road-safety-project/0.1 (educational data engineering project)"
TIMEOUT_SECONDS = 20


def build_session() -> requests.Session:
    """HTTP session with retries (exponential backoff) on transient errors."""
    retry = Retry(
        total=3,
        backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    session = requests.Session()
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers["User-Agent"] = USER_AGENT
    return session


def _text(item: Element, tag: str) -> str | None:
    node = item.find(tag)
    return node.text.strip() if node is not None and node.text else None


def _to_iso(value: str | None) -> str | None:
    """RFC 822 date -> ISO 8601. Unparseable values are kept as-is (bronze = raw)."""
    if not value:
        return None
    try:
        return parsedate_to_datetime(value).isoformat()
    except (TypeError, ValueError):
        return value


def parse_rss(xml_bytes: bytes, source: str) -> list[dict]:
    """Parse an RSS 2.0 document into flat records."""
    root = SafeET.fromstring(xml_bytes)
    return [
        {
            "title": _text(item, "title"),
            "content": _text(item, "description"),
            "url": _text(item, "link"),
            "published_at": _to_iso(_text(item, "pubDate")),
            "source": source,
        }
        for item in root.iter("item")
    ]


def load_sources(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as file:
        return yaml.safe_load(file)["sources"]


def ingest(sources_path: Path = SOURCES_PATH, bronze_dir: Path = BRONZE_DIR) -> Path:
    """Fetch every configured feed and write one timestamped bronze file."""
    sources = load_sources(sources_path)
    session = build_session()
    now = datetime.now(timezone.utc)

    records: list[dict] = []
    failures = 0
    for source in sources:
        try:
            response = session.get(source["url"], timeout=TIMEOUT_SECONDS)
            response.raise_for_status()
            items = parse_rss(response.content, source["name"])
        except (requests.RequestException, ParseError, DefusedXmlException) as exc:
            failures += 1
            logger.error("Source %s failed: %s", source["name"], exc)
            continue
        logger.info("Source %s: %d items", source["name"], len(items))
        for item in items:
            item["ingested_at"] = now.isoformat()
        records.extend(items)

    if failures == len(sources):
        raise RuntimeError("All sources failed; nothing was written.")

    out_dir = bronze_dir / f"ingest_date={now:%Y-%m-%d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"news_{now:%H%M%S}.json"
    out_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Wrote %d records to %s", len(records), out_path)
    return out_path


def main() -> None:
    setup_logging()
    ingest()


if __name__ == "__main__":
    main()