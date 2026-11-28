"""Create labelled synthetic fixtures, never human-collected observations."""

import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = (
    "date", "start_time", "location", "duration_minutes", "cars", "bikes",
    "buses", "pedestrians", "weather", "notes",
)


def generate_rows(days=45, windows_per_day=10, seed=42):
    """Return reproducible artificial counts for testing the application."""
    rng = random.Random(seed)
    first = date(2026, 12, 1) - timedelta(days=days - 1)
    rows = []
    for offset in range(days):
        observed_date = first + timedelta(days=offset)
        for window in range(windows_per_day):
            minute = 8 * 60 + window * 5
            rows.append({
                "date": observed_date.isoformat(),
                "start_time": f"{minute // 60:02}:{minute % 60:02}",
                "location": rng.choice(("SYNTHETIC North", "SYNTHETIC South")),
                "duration_minutes": 5,
                "cars": rng.randint(0, 60),
                "bikes": rng.randint(0, 15),
                "buses": rng.randint(0, 6),
                "pedestrians": rng.randint(0, 40),
                "weather": rng.choice(("dry", "rain", "drizzle")),
                "notes": "SYNTHETIC TEST DATA - not measured or observed",
            })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "data/synthetic_observations.csv")
    args = parser.parse_args()
    output = args.output.resolve()
    if output == (ROOT / "data/observations.csv").resolve():
        parser.error("The real observation template cannot be used for synthetic output")
    if output.exists():
        parser.error("Output already exists; choose a new path to avoid replacing data")
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = generate_rows()
    with output.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Created {len(rows)} labelled synthetic rows: {output}")


if __name__ == "__main__":
    main()
