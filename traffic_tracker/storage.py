"""CSV validation and transactional SQLite loading. CSV is the source of truth."""

import csv
import math
import os
import re
import sqlite3
import tempfile
from contextlib import closing
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
FIELDS = (
    "date", "start_time", "location", "duration_minutes", "cars", "bikes",
    "buses", "pedestrians", "weather", "notes",
)
COUNTS = ("cars", "bikes", "buses", "pedestrians")
WEATHER = ("dry", "rain", "drizzle", "snow")


def today() -> str:
    """Use the collection location's calendar day, including daylight saving."""
    return datetime.now(ZoneInfo("Europe/Dublin")).date().isoformat()
