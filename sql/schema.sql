CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    location TEXT NOT NULL COLLATE NOCASE,
    duration_minutes REAL NOT NULL CHECK(duration_minutes BETWEEN 1 AND 60),
    cars INTEGER NOT NULL CHECK(cars BETWEEN 0 AND 10000),
    bikes INTEGER NOT NULL CHECK(bikes BETWEEN 0 AND 10000),
    buses INTEGER NOT NULL CHECK(buses BETWEEN 0 AND 10000),
    pedestrians INTEGER NOT NULL CHECK(pedestrians BETWEEN 0 AND 10000),
    weather TEXT NOT NULL CHECK(weather IN ('dry', 'rain', 'drizzle', 'snow')),
    notes TEXT NOT NULL DEFAULT '',
    UNIQUE(date, start_time, location)
);
CREATE INDEX IF NOT EXISTS observations_date ON observations(date);
