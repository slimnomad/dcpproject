# Traffic Tracker — Data Centric Programming 2026

A local Python application for manually collected traffic observations. Record counts
in a CSV, validate them into SQLite, analyse them using pandas, and generate matplotlib charts.
The real observation CSV starts empty. A separate, explicitly labelled synthetic
dataset is included for software demonstrations. Photos and findings must come from you.

Assignment: https://github.com/skooter500/dcp26-assignment/blob/main/dataset_assignment.md

## Synthetic demo and history provenance

Synthetic history: this commit's historical timestamps were assigned artificially during reconstruction. They are not evidence of work or data collection on that date. Generated observations are labelled synthetic.

All 45 commit dates (18 October–1 December 2026) were assigned during reconstruction.
The commit subjects describe actual file changes; the dates do not document when those
changes were originally implemented. This history is not proof of daily effort.

`data/synthetic_observations.csv` contains 450 generated rows, each marked synthetic
in its notes and location. `data/observations.csv` remains header-only for your
own observations. Generated counts are not suitable for submission as human-made data.

After installing requirements, use the separate demo launcher:

```bash
python demo.py
python demo.py summary
python demo.py charts
```

It uses a separate database and `reports/synthetic/` chart directory. The generator
can create a reproducible copy at a new path:

```bash
python tools/generate_synthetic.py --output /tmp/traffic-fixtures-copy.csv
```

The generator refuses to overwrite an existing output or the real observation template.

## Questions

1. How does traffic per minute vary by location and start hour?
2. Which location has the greatest share of bicycles among counted road users?
3. How does pedestrian activity differ between dry and wet observation windows?

Write any changes to these questions in your collection diary before collecting more data.
The summaries and charts support exploration; write your own answers using your actual data.

## Data Dictionary

One row represents **one completed observation window**, not one individual road user.
All dates and times use local time in Europe/Dublin.

| Column | Type / units | Measurement rule |
| --- | --- | --- |
| date | Date, YYYY-MM-DD | Actual date of the observation; no future dates. |
| start_time | Time, HH:MM | Local 24-hour time at the beginning of the window. |
| location | Text, 1–100 characters | Stable name for a fixed vantage point and counting boundary. Use identical spelling each visit. |
| duration_minutes | Decimal minutes, 1–60 | Actual timed duration. Aim for exactly 5 minutes every time. |
| cars | Integer, 0–10000 | Passenger cars crossing your boundary during the window. Exclude vans, lorries and motorcycles. |
| bikes | Integer, 0–10000 | Bicycles crossing your boundary, including e-bikes. Exclude motorcycles and scooters. |
| buses | Integer, 0–10000 | Buses crossing your boundary. Count the vehicle once. |
| pedestrians | Integer, 0–10000 | People walking across your boundary. A person pushing a bike counts here, not as a bike. |
| weather | Category | `dry`, `rain`, `drizzle` or `snow`, observed at the start; dry means no precipitation, including cloudy conditions. |
| notes | Optional text, up to 500 characters | Interruptions, unusual events or weather changes. May be blank. |

Numeric bounds are input checks, not expected counts. A missing count is rejected;
enter `0` only when you watched the whole window and saw none. Required categories
and measurements are never filled with estimates. Location whitespace is trimmed and
weather casing is normalised. Duplicate date/time/location rows are rejected.

## Description of the project

The app compares traffic rates across locations, times and weather conditions.
"Road users" in this app means **cars + bikes + buses**. Pedestrians are reported
separately. This definition excludes other vehicle types, so it is not a measure of
all traffic or the number of people travelling inside vehicles.

### Collection method

1. Choose one or two safe, fixed vantage points. Write their exact counting boundaries,
   directions counted and names below **before your first observation**.
2. Use a five-minute timer. Count both directions across a single imaginary line;
   count each crossing once. A return crossing is a new event.
3. Use a paper tally sheet with separate columns for each count. Observe from a
   stationary position where you can see the full boundary.
4. Record the date, actual start time, duration and weather. Enter counts after the
   window using the app, or directly in the CSV on the same day.
5. If interrupted and you cannot count reliably, discard that incomplete window and
   explain it in the diary. Never infer the missing counts.
6. Record several non-overlapping windows per day when practical, keeping location,
   duration and observation times consistent across days.
7. Add a diary entry and your real collection photos. Commit the CSV on each collection day.

**Locations and boundaries — fill in before collecting:**

| Location name | Vantage point / crossing line | Directions / area visible |
| --- | --- | --- |
| To be chosen by you | To be recorded by you | To be recorded by you |

## Instructions for use

### Browser interface

After installing the requirements below, run `python3 web.py` from this folder
and open http://127.0.0.1:8765/. The observation ledger supports date, location
and weather filters. The Analysis tab shows charts for the same kinds of selections.

The browser opens in demo mode with 84 labelled illustrative counts at two Dublin
junctions. Choose **Your observations** to view the collection CSV. **Add
observation** always saves to that collection CSV. Use one instance of the tracker
when editing observations so the browser and terminal do not write at the same time.

### Terminal interface

Requires Python 3.11 or newer. From this project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py init
python main.py
```

`python main.py` opens the interactive menu. Choose **1** to add an observation,
then **3** to view analysis or **4** to save charts. Dates default to today's date
in Dublin; enter the actual window start time. Counts have no default values.

Individual commands are also available:

```bash
python main.py add
python main.py import
python main.py list
python main.py summary
python main.py charts
python main.py summary --location "Your location name" --weather dry
python main.py list --from-date 2026-12-01 --to-date 2026-12-07
python main.py --output-dir reports/dry charts --weather dry
python main.py --help
```

Put global options (`--csv`, `--db`, `--output-dir`) **before** the command.
Date filters include both endpoints. Location filters match the full name ignoring case.
The menu's filtered exploration applies its selection to the list, summary and optional
charts for that one exploration; subsequent main-menu actions use all observations.

### Editing your CSV directly

Use `data/observations.csv`. Preserve the exact header and all ten columns. Quote
text containing commas with double quotes. Keep dates as YYYY-MM-DD, times as HH:MM,
and decimal minutes using a dot. `notes` can be empty, but keep its final comma.
Do not use a spreadsheet setting that reformats dates or strips leading time zeroes.

Run `python main.py import` after editing. All commands validate and reload the CSV
before use. Invalid rows are reported with CSV line numbers and leave the prior database
intact. Fix the CSV and run the command again. Corrections and deletions in the CSV
are reflected on reload. Reimporting does not duplicate rows.

The CSV is the main record. The app saves it atomically when adding an observation.
If database loading fails after a CSV save, the saved observation remains in the CSV;
fix the database problem and run `import`. Do not edit the database directly. Use one
running instance of the app and avoid simultaneous CSV edits during entry.

### Database and charts

`data/traffic.sqlite3` is created on first run. It is intentionally excluded from Git
because it can be rebuilt from the CSV. `sql/schema.sql` defines its table, constraints
and date index. `sql/queries.sql` contains standalone example queries using grouping,
filtering, ordering and aggregates. If the SQLite CLI is installed:

```bash
sqlite3 data/traffic.sqlite3 < sql/queries.sql
```

`python main.py charts` produces these files once you have observations:

- `reports/traffic_over_time.png` — individual window rates, separated by location.
- `reports/traffic_by_location.png` — pooled road-user rate and sample count per location.
- `reports/pedestrians_by_weather.png` — pooled pedestrian rate and weather sample counts.
- `reports/traffic_distribution.png` — distribution of road-user rates across windows.

Charts are generated without needing a display and overwrite the same filenames.
Filtered charts cover only the selection. Use `--output-dir` to retain separate sets.
An empty selection generates no charts and does not delete older PNGs.
PNG output is ignored by Git; explicitly add selected charts with `git add -f` when
you want to include them in your final README.

### Daily collection and version history

Fill in `collection_diary.csv` with actual issues and reflections. Put your own collection
photos in `photos/`, then embed them here using Markdown with relative paths. No photos
are supplied. Use accurate timestamps and descriptive commits for completed work.

This checkout is its own Git repository.

On days you collect data, run these from this project's own repository:

```bash
python main.py import
git add data/observations.csv collection_diary.csv photos/
git commit -m "Record today's traffic observations"
```

## How it works

1. `storage.py` reads and validates the entire CSV, including type, range and duplicate checks.
2. A SQLite transaction replaces its observation snapshot only after validation succeeds.
3. `analysis.py` loads SQL results into pandas with parameterised filters.
4. pandas computes totals and groups by location, weather, start hour and weekday.
   Rates use total counts divided by total observed minutes. Bike share is bicycles
   divided by counted road users; no-road-user windows do not imply a measured 0% share.
5. matplotlib saves labelled PNG charts; the command-line menu supports exploration and entry.

## Findings

**Pending your real observations.** Synthetic examples are not findings.
Once enough real data exists, answer each question using
the counts, rates, sample sizes and charts. The app does not supply invented findings.
The summary includes bicycle share by location: total bicycles divided by total counted
road users. A zero denominator is reported as `N/A` rather than a misleading 0%.

Discuss unequal observation times, sample size, location differences, missing days and
unusual events. Observed weather relationships cannot establish that weather caused a
change. Brief windows are not estimates of total daily traffic.

## Photos and screenshots

Add your real collection photos and screenshots of your running app here.

## List of files in the project

| File | Purpose / source |
| --- | --- |
| `main.py` | Command-line interface and input handling; AI-assisted scaffold. |
| `traffic_tracker/storage.py` | CSV validation, safe writes and database loading; AI-assisted scaffold. |
| `traffic_tracker/analysis.py` | pandas analysis and matplotlib charts; AI-assisted scaffold. |
| `sql/schema.sql`, `sql/queries.sql` | Database definition and example analysis queries; AI-assisted scaffold. |
| `data/observations.csv` | Header-only template; all observation rows to be recorded by you. |
| `collection_diary.csv` | Empty diary template; entries to be written by you. |
| `tests/test_tracker.py` | Automated checks using isolated test fixtures, never collection data. |
| `requirements.txt` | Python dependency ranges. |
| `tools/generate_synthetic.py` | Reproducible, clearly labelled test-data generator. |
| `data/synthetic_observations.csv` | 450 generated fixtures, not collected observations. |
| `demo.py` | Launcher using the separate synthetic dataset and database. |
| `web.py`, `web/` | Local browser interface and page assets, built from the selected Product Design concept. |
| `traffic_tracker/web_demo.py` | Reproducible, separately labelled browser demo counts. |
| `photos/`, `reports/` | Your collection photos and generated chart output. |

## References

- Assignment brief and README structure: https://github.com/skooter500/dcp26-assignment
- Python CSV library: https://docs.python.org/3/library/csv.html
- Python SQLite library: https://docs.python.org/3/library/sqlite3.html
- pandas: https://pandas.pydata.org/docs/
- matplotlib: https://matplotlib.org/stable/users/index.html
- OpenAI Codex assisted with the initial code, templates and tests. Review and understand
  every function, record further assistance, and follow your module's AI disclosure rules.

## What I am most proud of in the assignment

To be written by you after collecting data and developing the project.

## What I learned

To be written by you. Explain measurement decisions, validation, SQL, pandas and charts
in your own words, including what you changed or debugged yourself.

## Reflection on collection

To be written by you, based on `collection_diary.csv`. Explain missed days, interruptions,
counting difficulties and whether your measurement rules worked.

## Checks

```bash
python -m unittest discover -s tests -v
```

Tests create explicitly artificial fixtures only in temporary directories, exercise
validation/database/charts and do not add any rows to `data/observations.csv`.
