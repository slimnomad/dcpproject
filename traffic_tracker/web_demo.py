"""Reproducible, illustrative data for the browser preview."""

import csv
from datetime import date, timedelta
from pathlib import Path

from .storage import FIELDS, today

LOCATIONS = ("Dame St / S. Great George’s St", "O’Connell St / Abbey St")


def write_demo_csv(path: Path) -> None:
    """Write the mockup's synthetic counts to the web server's temporary directory."""
    end = min(date(2026, 12, 1), date.fromisoformat(today()))
    start = end - timedelta(days=13)
    seed = 11287

    def pick(low: int, high: int) -> int:
        nonlocal seed
        seed = (1664525 * seed + 1013904223) % (2**32)
        return low + seed * (high - low + 1) // (2**32)

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        for day in range(14):
            observed = start + timedelta(days=day)
            weekend = observed.weekday() >= 5
            times = (
                ("10:20", "10:30", "12:05", "12:15", "15:40", "15:50")
                if weekend else ("08:05", "08:15", "12:20", "12:30", "17:10", "17:20")
            )
            conditions = ("dry", "dry", "dry", "drizzle", "rain")
            weather = (
                ["dry", "drizzle", "rain"] if day == 13
                else [conditions[pick(0, 4)] for _ in range(3)]
            )
            for window, start_time in enumerate(times):
                peak = not weekend and window not in (2, 3)
                site = 1 - day % 2 if window in (2, 3) else day % 2
                condition = weather[window // 2]
                cars = pick(12, 43) if peak else pick(8, 29)
                bikes = pick(3, 10) if peak else pick(1, 7)
                buses = pick(4, 10) if peak else pick(2, 7)
                pedestrians = pick(28, 85) if window >= 2 else pick(20, 55)
                writer.writerow((
                    observed.isoformat(), start_time, LOCATIONS[site], 5,
                    cars + (8 if site == 0 else 0), bikes, buses + (2 if site == 1 else 0),
                    pedestrians + (20 if site == 1 else 0) - (12 if condition == "rain" else 0),
                    condition, "Illustrative demo count",
                ))
