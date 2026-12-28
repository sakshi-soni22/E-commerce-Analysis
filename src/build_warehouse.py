"""
Build the SQLite warehouse from the cleaned CSVs.

    python src/build_warehouse.py

Creates data/warehouse.db using sql/00_schema.sql, then loads each table.
"""
from __future__ import annotations

import pandas as pd

from db import DB_PATH, SQL_DIR, get_conn, ROOT

PROC = ROOT / "data" / "processed"


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = get_conn()
    conn.executescript((SQL_DIR / "00_schema.sql").read_text())

    def load(table: str, df: pd.DataFrame) -> None:
        df.to_sql(table, conn, if_exists="append", index=False)
        print(f"  loaded {table:<18} {len(df):>8,} rows")

    cust = pd.read_csv(PROC / "customers.csv", parse_dates=["signup_date"])
    cust["signup_date"] = cust["signup_date"].dt.strftime("%Y-%m-%d")
    load("dim_customers", cust)

    load("dim_products", pd.read_csv(PROC / "products.csv"))

    orders = pd.read_csv(PROC / "orders.csv", parse_dates=["order_date"])
    orders["order_date"] = orders["order_date"].dt.strftime("%Y-%m-%d")
    load("fact_orders", orders)

    items = pd.read_csv(PROC / "order_items.csv")
    load("fact_order_items", items[["order_id", "product_id", "quantity", "unit_price",
                                    "discount_pct", "gross_amount", "discount_amount",
                                    "net_amount", "cogs"]])

    spend = pd.read_csv(PROC / "marketing_spend.csv", parse_dates=["month"])
    spend["month"] = spend["month"].dt.strftime("%Y-%m")
    load("marketing_spend", spend)

    conn.commit()
    conn.close()
    print(f"Warehouse ready: {DB_PATH}")


if __name__ == "__main__":
    main()
