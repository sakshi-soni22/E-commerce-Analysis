"""Small helpers for working with the SQLite warehouse."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "warehouse.db"
SQL_DIR = ROOT / "sql"


def get_conn(path: Path = DB_PATH) -> sqlite3.Connection:
    return sqlite3.connect(path)


def run_sql_file(name: str, conn: sqlite3.Connection | None = None) -> pd.DataFrame:
    """Run a query file from /sql (e.g. '01_kpi_overview.sql') and return a DataFrame."""
    own = conn is None
    conn = conn or get_conn()
    try:
        return pd.read_sql_query((SQL_DIR / name).read_text(), conn)
    finally:
        if own:
            conn.close()
