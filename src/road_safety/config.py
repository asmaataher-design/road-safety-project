"""Central place for project paths."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
SILVER_DIR = DATA_DIR / "silver"
QUARANTINE_DIR = DATA_DIR / "quarantine"
GAZETTEER_PATH = ROOT_DIR / "config" / "gazetteer.yaml"
BRONZE_DIR = DATA_DIR / "bronze"
SOURCES_PATH = ROOT_DIR / "config" / "sources.yaml"