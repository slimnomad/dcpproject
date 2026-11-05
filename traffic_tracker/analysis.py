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
