"""
Clean the raw CSVs and write analysis-ready tables to data/processed/.

Every fix is recorded in a data-quality log (reports/data_quality_log.csv) so
the cleaning is auditable -- a habit worth showing in a portfolio.

Usage:
    python src/clean_data.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

VALID_REGIONS = ["North", "South", "East", "West", "Central"]
VALID_STATUS = ["Completed", "Returned", "Cancelled"]


class QualityLog:
    """Collects (table, issue, action, rows_affected) entries."""

    def __init__(self) -> None:
        self.rows: list[dict] = []

    def add(self, table: str, issue: str, action: str, n: int) -> None:
        self.rows.append({"table": table, "issue": issue, "action": action, "rows_affected": int(n)})

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)


# ----------------------------------------------------------------------------- customers
def clean_customers(df: pd.DataFrame, log: QualityLog) -> pd.DataFrame:
    df = df.copy()

    n = df.duplicated().sum()
    df = df.drop_duplicates()
    log.add("customers", "Exact duplicate rows", "Dropped duplicates", n)

    before = df["region"].copy()
    df["region"] = df["region"].str.strip().str.title()
    log.add("customers", "Inconsistent region casing / whitespace",
            "Stripped whitespace and title-cased", (before != df["region"]).sum())

    bad_region = ~df["region"].isin(VALID_REGIONS)
    log.add("customers", "Region not in valid list", "Set to 'Unknown'", bad_region.sum())
    df.loc[bad_region, "region"] = "Unknown"

    n = df["acquisition_channel"].isna().sum()
    df["acquisition_channel"] = df["acquisition_channel"].fillna("Unknown")
    log.add("customers", "Missing acquisition_channel", "Filled with 'Unknown'", n)

    n = df["age_group"].isna().sum()
    df["age_group"] = df["age_group"].fillna("Unknown")
    log.add("customers", "Missing age_group", "Filled with 'Unknown'", n)

    df["signup_date"] = pd.to_datetime(df["signup_date"])
    return df.reset_index(drop=True)


# ----------------------------------------------------------------------------- orders
def parse_mixed_dates(s: pd.Series) -> pd.Series:
    """Parse a column that mixes ISO (2025-03-05) and '05-Mar-2025' formats."""
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    alt = pd.to_datetime(s, format="%d-%b-%Y", errors="coerce")
    return iso.fillna(alt)


def clean_orders(df: pd.DataFrame, customers: pd.DataFrame, log: QualityLog) -> pd.DataFrame:
    df = df.copy()

    n = df.duplicated().sum()
    df = df.drop_duplicates()
    log.add("orders", "Exact duplicate rows", "Dropped duplicates", n)

    n = df["order_id"].duplicated().sum()
    df = df.drop_duplicates(subset="order_id", keep="first")
    log.add("orders", "Duplicate order_id after exact-dup removal", "Kept first", n)

    parsed = parse_mixed_dates(df["order_date"])
    n_alt = (pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce").isna()).sum()
    log.add("orders", "Mixed date formats (dd-Mon-YYYY)", "Parsed to datetime", n_alt)
    n_bad = parsed.isna().sum()
    log.add("orders", "Unparseable order_date", "Dropped rows", n_bad)
    df["order_date"] = parsed
    df = df.dropna(subset=["order_date"])

    before = df["status"].copy()
    df["status"] = df["status"].str.strip().str.title()
    log.add("orders", "Inconsistent status casing", "Title-cased", (before != df["status"]).sum())
    bad = ~df["status"].isin(VALID_STATUS)
    log.add("orders", "Invalid status", "Dropped rows", bad.sum())
    df = df[~bad]

    n = df["payment_method"].isna().sum()
    df["payment_method"] = df["payment_method"].fillna("Unknown")
    log.add("orders", "Missing payment_method", "Filled with 'Unknown'", n)

    orphan = ~df["customer_id"].isin(customers["customer_id"])
    log.add("orders", "customer_id not in customers (orphan)", "Dropped rows", orphan.sum())
    df = df[~orphan]

    return df.reset_index(drop=True)


# ----------------------------------------------------------------------------- items
def clean_items(df: pd.DataFrame, orders: pd.DataFrame, products: pd.DataFrame,
                log: QualityLog) -> pd.DataFrame:
    df = df.copy()

    bad_qty = df["quantity"] <= 0
    log.add("order_items", "Zero / negative quantity", "Dropped rows", bad_qty.sum())
    df = df[~bad_qty]

    # Price outlier: compare with the catalogue price. Anything >3x catalogue is an error.
    cat_price = df["product_id"].map(products.set_index("product_id")["unit_price"])
    outlier = df["unit_price"] > 3 * cat_price
    log.add("order_items", "Unit price > 3x catalogue price (outlier)",
            "Replaced with catalogue price", outlier.sum())
    df.loc[outlier, "unit_price"] = cat_price[outlier]

    orphan = ~df["order_id"].isin(orders["order_id"])
    log.add("order_items", "order_id not in cleaned orders (orphan)", "Dropped rows", orphan.sum())
    df = df[~orphan]

    # Derived money columns
    df["gross_amount"] = (df["quantity"] * df["unit_price"]).round(2)
    df["discount_amount"] = (df["gross_amount"] * df["discount_pct"] / 100).round(2)
    df["net_amount"] = (df["gross_amount"] - df["discount_amount"]).round(2)
    cost = df["product_id"].map(products.set_index("product_id")["unit_cost"])
    df["cogs"] = (df["quantity"] * cost).round(2)
    return df.reset_index(drop=True)


def drop_itemless_orders(orders: pd.DataFrame, items: pd.DataFrame, log: QualityLog) -> pd.DataFrame:
    """Orders whose every line item was removed carry no revenue information."""
    empty = ~orders["order_id"].isin(items["order_id"])
    log.add("orders", "Order with no valid line items", "Dropped rows", empty.sum())
    return orders[~empty].reset_index(drop=True)


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    log = QualityLog()

    products = pd.read_csv(RAW / "products.csv")
    customers = clean_customers(pd.read_csv(RAW / "customers.csv"), log)
    orders = clean_orders(pd.read_csv(RAW / "orders.csv"), customers, log)
    items = clean_items(pd.read_csv(RAW / "order_items.csv"), orders, products, log)
    orders = drop_itemless_orders(orders, items, log)
    spend = pd.read_csv(RAW / "marketing_spend.csv", parse_dates=["month"])

    products.to_csv(PROC / "products.csv", index=False)
    customers.to_csv(PROC / "customers.csv", index=False)
    orders.to_csv(PROC / "orders.csv", index=False)
    items.to_csv(PROC / "order_items.csv", index=False)
    spend.to_csv(PROC / "marketing_spend.csv", index=False)

    qlog = log.to_frame()
    qlog.to_csv(REPORTS / "data_quality_log.csv", index=False)
    print(qlog.to_string(index=False))
    print(f"\nClean tables written to {PROC}")


if __name__ == "__main__":
    main()
