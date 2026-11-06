"""SQL-backed pandas summaries and headless matplotlib charts."""

import sqlite3
import os
from contextlib import closing
from pathlib import Path

import pandas as pd

from .storage import COUNTS, ROOT


def load_frame(db_path: Path, filters: dict | None = None) -> pd.DataFrame:
    """Read an optional selection using SQL parameters for all user input."""
    clauses, parameters = [], []
    for name, value in (filters or {}).items():
        if value is None or value == "":
            continue
        if name == "location":
            clauses.append("location = ? COLLATE NOCASE")
        elif name == "weather":
            clauses.append("weather = ?")
        elif name == "from_date":
            clauses.append("date >= ?")
        elif name == "to_date":
            clauses.append("date <= ?")
        else:
            raise ValueError(f"Unknown filter: {name}")
        parameters.append(value)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    with closing(sqlite3.connect(db_path)) as connection:
        frame = pd.read_sql_query(
            "SELECT * FROM observations" + where + " ORDER BY date, start_time, location",
            connection, params=parameters,
        )
    frame["timestamp"] = pd.to_datetime(frame["date"] + " " + frame["start_time"])
    frame["road_users"] = frame["cars"] + frame["bikes"] + frame["buses"]
    frame["road_users_per_minute"] = frame["road_users"] / frame["duration_minutes"]
    frame["pedestrians_per_minute"] = frame["pedestrians"] / frame["duration_minutes"]
    return frame


def rates_by(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    """Compute pooled rates (total count / total observed minutes), not raw totals."""
    working = frame.copy()
    if column == "location":
        # Preserve the first spelling while combining location names case-insensitively.
        names = working["location"].groupby(working["location"].str.casefold()).first()
        working["location"] = working["location"].str.casefold().map(names)
    grouped = working.groupby(column).agg(
        windows=("id", "count"), minutes=("duration_minutes", "sum"),
        road_users=("road_users", "sum"), pedestrians=("pedestrians", "sum"),
        bikes=("bikes", "sum"),
    )
    grouped["road_users_per_minute"] = grouped["road_users"] / grouped["minutes"]
    grouped["pedestrians_per_minute"] = grouped["pedestrians"] / grouped["minutes"]
    grouped["bike_share_percent"] = (
        100 * grouped["bikes"] / grouped["road_users"].where(grouped["road_users"] != 0)
    )
    return grouped


def summary_text(frame: pd.DataFrame) -> str:
    """Summarise the selected observations without inventing conclusions."""
    if frame.empty:
        return "No observations match. Add a count or change your filters."
    minutes = frame["duration_minutes"].sum()
    road_users = frame["road_users"].sum()
    totals = frame[list(COUNTS)].sum()
    bike_share = f"{100 * totals['bikes'] / road_users:.1f}%" if road_users else "N/A (no road users)"
    lines = [
        f"{len(frame)} observation windows across {frame['date'].nunique()} days",
        f"Dates: {frame['date'].min()} to {frame['date'].max()}",
        f"Minutes observed: {minutes:g}",
        "Counts: " + ", ".join(f"{name}={int(totals[name])}" for name in COUNTS),
        f"Road users per minute: {road_users / minutes:.2f} (cars + bikes + buses)",
        f"Pedestrians per minute: {totals['pedestrians'] / minutes:.2f}",
        f"Bikes as a share of counted road users: {bike_share}",
    ]
    for column in ("location", "weather"):
        grouped = rates_by(frame, column)[
            ["windows", "minutes", "road_users_per_minute", "pedestrians_per_minute", "bike_share_percent"]
        ]
        lines.extend([f"\nBy {column} (pooled rates; bicycle share is a percentage):",
                      grouped.round(2).to_string(na_rep="N/A")])
    working = frame.assign(hour=frame["timestamp"].dt.hour)
    lines.extend(["\nBy start hour:", rates_by(working, "hour").round(2).to_string(na_rep="N/A")])
    working = frame.assign(weekday=frame["timestamp"].dt.dayofweek)
    weekdays = rates_by(working, "weekday")
    weekdays.index = weekdays.index.map(
        dict(enumerate(("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")))
    )
    lines.extend(["\nBy day of week:", weekdays.round(2).to_string(na_rep="N/A")])
    lines.append("\nSmall samples and differences in location/time can explain apparent patterns.")
    return "\n".join(lines)
