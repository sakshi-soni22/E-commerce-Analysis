"""Unit tests for the cleaning logic.  Run with:  pytest -q"""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from clean_data import (QualityLog, clean_customers, clean_items, clean_orders,  # noqa: E402
                        drop_itemless_orders, parse_mixed_dates)


@pytest.fixture
def log():
    return QualityLog()


def test_parse_mixed_dates_handles_both_formats():
    s = pd.Series(["2025-03-05", "05-Mar-2025", "garbage"])
    out = parse_mixed_dates(s)
    assert out.iloc[0] == out.iloc[1] == pd.Timestamp("2025-03-05")
    assert pd.isna(out.iloc[2])


def test_clean_customers_normalises_region_and_dedupes(log):
    df = pd.DataFrame({
        "customer_id": ["C1", "C1", "C2", "C3"],
        "signup_date": ["2025-01-01"] * 4,
        "region": ["North", "North", " SOUTH ", "Atlantis"],
        "segment": ["Consumer"] * 4,
        "acquisition_channel": ["Email", "Email", None, "Direct"],
        "age_group": ["25-34", "25-34", "25-34", None],
    })
    out = clean_customers(df, log)
    assert len(out) == 3
    assert set(out["region"]) == {"North", "South", "Unknown"}
    assert (out["acquisition_channel"] == "Unknown").sum() == 1
    assert (out["age_group"] == "Unknown").sum() == 1


def test_clean_orders_fixes_status_dates_and_orphans(log):
    customers = pd.DataFrame({"customer_id": ["C1"]})
    df = pd.DataFrame({
        "order_id": ["O1", "O2", "O2", "O3"],
        "customer_id": ["C1", "C1", "C1", "C999"],
        "order_date": ["2025-01-02", "03-Feb-2025", "03-Feb-2025", "2025-01-05"],
        "status": ["completed", "RETURNED", "RETURNED", "Completed"],
        "payment_method": [None, "PayPal", "PayPal", "PayPal"],
        "device": ["Mobile"] * 4,
        "shipping_fee": [0.0] * 4,
    })
    out = clean_orders(df, customers, log)
    assert list(out["order_id"]) == ["O1", "O2"]          # duplicate + orphan removed
    assert list(out["status"]) == ["Completed", "Returned"]
    assert out["order_date"].iloc[1] == pd.Timestamp("2025-02-03")
    assert out["payment_method"].iloc[0] == "Unknown"


def test_clean_items_drops_bad_qty_fixes_outlier_and_computes_money(log):
    products = pd.DataFrame({"product_id": ["P1"], "unit_price": [100.0], "unit_cost": [60.0]})
    orders = pd.DataFrame({"order_id": ["O1"]})
    df = pd.DataFrame({
        "order_id": ["O1", "O1", "O1"],
        "product_id": ["P1"] * 3,
        "quantity": [2, 0, 1],
        "unit_price": [100.0, 100.0, 99999.0],
        "discount_pct": [10, 0, 0],
    })
    out = clean_items(df, orders, products, log)
    assert len(out) == 2                                   # qty=0 dropped
    assert out["unit_price"].max() == 100.0                # outlier replaced
    first = out.iloc[0]
    assert first["gross_amount"] == 200.0
    assert first["discount_amount"] == 20.0
    assert first["net_amount"] == 180.0
    assert first["cogs"] == 120.0


def test_drop_itemless_orders(log):
    orders = pd.DataFrame({"order_id": ["O1", "O2"]})
    items = pd.DataFrame({"order_id": ["O1"]})
    out = drop_itemless_orders(orders, items, log)
    assert list(out["order_id"]) == ["O1"]
