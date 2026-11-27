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

    def test_invalid_measurements_are_rejected(self):
        cases = (
            {"date": "2000-02-30"}, {"date": "2999-01-01"},
            {"date": "20000101"}, {"start_time": "24:00"}, {"start_time": "8:00"},
            {"cars": ""}, {"cars": "-1"}, {"cars": "1.5"}, {"cars": "10001"},
            {"location": " "}, {"weather": "unknown"}, {"duration_minutes": "0"},
            {"duration_minutes": "nan"}, {"duration_minutes": "inf"},
            {"duration_minutes": "61"}, {"notes": "x" * 501},
        )
        for changes in cases:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate_observation(fixture(**changes))

    def test_cleaning_preserves_measured_zero_and_optional_notes(self):
        row = validate_observation(fixture(cars=0, notes="", weather=" RAIN ", location=" Test place "))
        self.assertEqual(row["cars"], 0)
        self.assertEqual(row["weather"], "rain")
        self.assertEqual(row["location"], "Test place")
        self.assertEqual(row["notes"], "")

    def test_csv_quotes_and_unicode_round_trip(self):
        add_observation(self.csv, fixture(location="TEST, café", notes='TEST: "quoted", comma'))
        row = read_observations(self.csv)[0]
        self.assertEqual(row["location"], "TEST, café")
        self.assertEqual(row["notes"], 'TEST: "quoted", comma')

    def test_wrong_header_or_row_width_is_rejected(self):
        self.csv.write_text("date,cars\n2000-01-01,3\n")
        with self.assertRaisesRegex(ValueError, "header"):
            read_observations(self.csv)
        for row in ("2000-01-01,08:00\n", ",".join(str(i) for i in range(11)) + "\n"):
            self.csv.write_text(",".join(FIELDS) + "\n" + row)
            with self.assertRaisesRegex(ValueError, "wrong number"):
                read_observations(self.csv)

    def test_duplicate_entry_leaves_csv_unchanged(self):
        add_observation(self.csv, fixture())
        before = self.csv.read_bytes()
        with self.assertRaisesRegex(ValueError, "already exists"):
            add_observation(self.csv, fixture(location="test LOCATION"))
        self.assertEqual(self.csv.read_bytes(), before)

    def test_duplicate_csv_rows_are_rejected(self):
        self.write_rows([fixture(), fixture(location="test location")])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            sync_database(self.csv, self.db)

    def test_empty_template_initialises_database_and_analysis(self):
        self.assertEqual(sync_database(self.csv, self.db), 0)
        frame = load_frame(self.db)
        self.assertTrue(frame.empty)
        self.assertIn("No observations", summary_text(frame))
        self.assertEqual(create_charts(frame, self.root / "charts"), [])
        initialise_csv(self.csv)
        self.assertEqual(read_observations(self.csv), [])

    def test_invalid_csv_reports_lines_and_preserves_database(self):
        self.write_rows([fixture()])
        sync_database(self.csv, self.db)
        self.write_rows([fixture(cars=""), fixture(start_time="09:00", bikes="-1")])
        with self.assertRaises(ValueError) as error:
            sync_database(self.csv, self.db)
        self.assertIn("line 2", str(error.exception))
        self.assertIn("line 3", str(error.exception))
        self.assertEqual(len(load_frame(self.db)), 1)
        self.assertEqual(load_frame(self.db).iloc[0]["cars"], 10)

    def test_reimports_are_idempotent_and_reflect_corrections_and_deletions(self):
        self.write_rows([fixture(), fixture(start_time="09:00")])
        self.assertEqual(sync_database(self.csv, self.db), 2)
        self.assertEqual(sync_database(self.csv, self.db), 2)
        self.assertEqual(len(load_frame(self.db)), 2)
        self.write_rows([fixture(cars="25")])
        sync_database(self.csv, self.db)
        self.assertEqual(len(load_frame(self.db)), 1)
        self.assertEqual(load_frame(self.db).iloc[0]["cars"], 25)

    def test_sql_failure_rolls_back_snapshot_replacement(self):
        self.write_rows([fixture()])
        sync_database(self.csv, self.db)
        with closing(sqlite3.connect(self.db)) as connection, connection:
            connection.execute("""
                CREATE TRIGGER reject_test_insert BEFORE INSERT ON observations
                WHEN NEW.cars > 50 BEGIN SELECT RAISE(ABORT, 'TEST rejection'); END;
            """)
        self.write_rows([fixture(cars="99")])
        with self.assertRaises(sqlite3.IntegrityError):
            sync_database(self.csv, self.db)
        self.assertEqual(load_frame(self.db).iloc[0]["cars"], 10)

    def test_parameterised_filters_and_inclusive_dates(self):
        self.write_rows([fixture(), fixture(date="2000-01-02", weather="rain")])
        sync_database(self.csv, self.db)
        frame = load_frame(self.db, {"location": "TEST LOCATION", "from_date": "2000-01-02",
                                    "to_date": "2000-01-02", "weather": "rain"})
        self.assertEqual(len(frame), 1)
        self.assertTrue(load_frame(self.db, {"location": "' OR 1=1 --"}).empty)

    def test_rates_are_weighted_by_actual_observation_time(self):
        self.write_rows([
            fixture(cars="10", bikes="0", buses="0", duration_minutes="5"),
            fixture(start_time="09:00", location="test LOCATION", cars="90", bikes="0",
                    buses="0", duration_minutes="15"),
        ])
        sync_database(self.csv, self.db)
        rates = rates_by(load_frame(self.db), "location")
        self.assertEqual(len(rates), 1)
        self.assertAlmostEqual(rates.iloc[0]["road_users_per_minute"], 5.0)

    def test_zero_traffic_has_no_invented_bike_percentage(self):
        self.write_rows([fixture(cars="0", bikes="0", buses="0", pedestrians="0")])
        sync_database(self.csv, self.db)
        self.assertIn("N/A", summary_text(load_frame(self.db)))

    def test_cli_add_then_filtered_summary(self):
        raw = fixture(notes="")
        result, output = self.run_cli("add", inputs=[str(raw[field]) for field in FIELDS])
        self.assertEqual(result, 0, output)
        self.assertEqual(len(read_observations(self.csv)), 1)
        result, output = self.run_cli("summary", "--weather", "dry")
        self.assertEqual(result, 0, output)
        self.assertIn("1 observation windows", output)

    def test_cli_invalid_filters_and_bad_csv_fail_cleanly(self):
        result, output = self.run_cli("list", "--from-date", "2000-01-02", "--to-date", "2000-01-01")
        self.assertEqual(result, 1)
        self.assertIn("cannot be after", output)
        self.write_rows([fixture(cars="-1")])
        result, output = self.run_cli("import")
        self.assertEqual(result, 1)
        self.assertIn("CSV line 2", output)

    def test_menu_recovers_from_invalid_input(self):
        result, output = self.run_cli("menu", inputs=["bad", "2", "5", "", "", "bad date", "", "0"])
        self.assertEqual(result, 0, output)
        self.assertIn("Choose a number", output)
        self.assertIn("No observations", output)
        self.assertIn("YYYY-MM-DD", output)

    def test_single_zero_count_observation_produces_four_pngs(self):
        self.write_rows([fixture(cars="0", bikes="0", buses="0", pedestrians="0")])
        sync_database(self.csv, self.db)
        paths = create_charts(load_frame(self.db), self.root / "charts")
        self.assertEqual(len(paths), 4)
        for path in paths:
            self.assertEqual(path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            self.assertGreater(path.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
