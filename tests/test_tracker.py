"""Artificial software fixtures only. All files are confined to temporary directories."""

import csv
import io
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

from main import main
from traffic_tracker.analysis import create_charts, load_frame, rates_by, summary_text
from traffic_tracker.storage import (
    FIELDS, add_observation, initialise_csv, read_observations,
    sync_database, validate_observation,
)


def fixture(**changes):
    """Explicitly artificial row for testing, never a claimed traffic observation."""
    row = dict(zip(FIELDS, (
        "2000-01-01", "08:00", "TEST location", "5", "10", "2", "1", "4", "dry", "TEST ONLY",
    )))
    row.update(changes)
    return row


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.csv = self.root / "observations.csv"
        self.db = self.root / "traffic.sqlite3"
        initialise_csv(self.csv)

    def write_rows(self, rows):
        with self.csv.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    def run_cli(self, *arguments, inputs=None):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            with patch("builtins.input", side_effect=inputs or []):
                result = main(["--csv", str(self.csv), "--db", str(self.db), *arguments])
        return result, output.getvalue()

