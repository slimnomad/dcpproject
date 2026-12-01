"""Run the tracker against explicitly synthetic observations."""

import sys
from pathlib import Path

from main import main

ROOT = Path(__file__).resolve().parent


if __name__ == "__main__":
    print("SYNTHETIC DEMO: all counts are generated, not observed.")
    raise SystemExit(main([
        "--csv", str(ROOT / "data/synthetic_observations.csv"),
        "--db", str(ROOT / "data/synthetic.sqlite3"),
        "--output-dir", str(ROOT / "reports/synthetic"),
        *(sys.argv[1:] or ["menu"]),
    ]))
