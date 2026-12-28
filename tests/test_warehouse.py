"""Integrity checks on the built warehouse (skipped if it hasn't been built)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from db import DB_PATH, get_conn, run_sql_file  # noqa: E402

pytestmark = pytest.mark.skipif(not DB_PATH.exists(), reason="run `python run_pipeline.py` first")


def test_no_orphan_keys():
    conn = get_conn()
    q = lambda s: conn.execute(s).fetchone()[0]  # noqa: E731
    assert q("SELECT COUNT(*) FROM fact_orders o LEFT JOIN dim_customers c USING(customer_id) WHERE c.customer_id IS NULL") == 0
    assert q("SELECT COUNT(*) FROM fact_order_items i LEFT JOIN fact_orders o USING(order_id) WHERE o.order_id IS NULL") == 0
    assert q("SELECT COUNT(*) FROM fact_order_items i LEFT JOIN dim_products p USING(product_id) WHERE p.product_id IS NULL") == 0
    conn.close()


def test_revenue_reconciles_between_queries():
    """Monthly trend must add up to the headline KPI -- a classic analyst sanity check."""
    conn = get_conn()
    kpi = run_sql_file("01_kpi_overview.sql", conn).iloc[0]
    monthly = run_sql_file("02_monthly_trend.sql", conn)
    assert abs(monthly["net_revenue"].sum() - kpi["net_revenue"]) < 1.0
    conn.close()


def test_category_revenue_reconciles():
    conn = get_conn()
    kpi = run_sql_file("01_kpi_overview.sql", conn).iloc[0]
    cat = run_sql_file("03_category_profitability.sql", conn)
    assert abs(cat["net_revenue"].sum() - kpi["net_revenue"]) < len(cat)   # rounding to $1 per row
    conn.close()


def test_rfm_covers_every_buying_customer():
    conn = get_conn()
    kpi = run_sql_file("01_kpi_overview.sql", conn).iloc[0]
    rfm = run_sql_file("06_rfm_segmentation.sql", conn)
    assert len(rfm) == kpi["buying_customers"]
    assert rfm["customer_id"].is_unique
    conn.close()
