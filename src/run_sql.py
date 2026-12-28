"""
Run every analysis query in /sql and save each result to reports/sql_outputs/.

    python src/run_sql.py
"""
from __future__ import annotations

import pandas as pd

from db import ROOT, SQL_DIR, get_conn, run_sql_file

OUT = ROOT / "reports" / "sql_outputs"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 200, "display.max_columns", 30)
    conn = get_conn()
    for f in sorted(SQL_DIR.glob("[0-9]*.sql")):
        if f.name.startswith("00_"):
            continue
        df = run_sql_file(f.name, conn)
        df.to_csv(OUT / f"{f.stem}.csv", index=False)
        print(f"\n=== {f.name}  ({len(df)} rows) ===")
        print(df.head(8).to_string(index=False))
    conn.close()


if __name__ == "__main__":
    main()
