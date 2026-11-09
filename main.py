"""Run the Traffic Tracker: python3 main.py (menu) or see --help."""

import argparse
import sqlite3
import sys
from datetime import date
from pathlib import Path

from traffic_tracker.analysis import create_charts, load_frame, summary_text
from traffic_tracker.storage import (
    FIELDS, ROOT, WEATHER, add_observation, initialise_csv, sync_database,
    today, validate_observation,
)


def iso_date(value: str) -> str:
    """Validate command-line date filters before querying SQLite."""
    try:
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use a calendar date in YYYY-MM-DD format") from exc
    return value
