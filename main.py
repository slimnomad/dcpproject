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


