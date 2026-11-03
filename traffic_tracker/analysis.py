"""SQL-backed pandas summaries and headless matplotlib charts."""

import sqlite3
import os
from contextlib import closing
from pathlib import Path

import pandas as pd

from .storage import COUNTS, ROOT


