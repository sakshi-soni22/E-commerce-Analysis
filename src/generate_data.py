"""
Generate a realistic, reproducible synthetic e-commerce dataset.

Why synthetic?  Real company data can't be shared publicly, and most public
datasets are already clean.  This generator produces data with realistic
business patterns (seasonality, growth, channel quality differences, discount
effects, returns) *and* deliberate data-quality problems so the cleaning step
has real work to do.

Outputs (data/raw/):
    customers.csv, products.csv, orders.csv, order_items.csv, marketing_spend.csv

Usage:
    python src/generate_data.py            # default seed = 42
    python src/generate_data.py --seed 7
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

START = pd.Timestamp("2024-01-01")
END = pd.Timestamp("2025-12-31")
N_CUSTOMERS = 6000

# ---------------------------------------------------------------- configuration
CATEGORIES = {
    # category: (n_products, price_low, price_high, margin_low, margin_high, base_return_rate)
    "Electronics": (25, 25, 450, 0.18, 0.30, 0.07),
    "Apparel": (35, 15, 120, 0.45, 0.62, 0.17),
    "Home & Kitchen": (30, 12, 180, 0.35, 0.50, 0.05),
    "Beauty": (20, 8, 70, 0.55, 0.70, 0.04),
    "Sports & Outdoors": (20, 15, 220, 0.30, 0.45, 0.08),
    "Books & Media": (15, 6, 40, 0.28, 0.40, 0.02),
}

CHANNELS = {
    # channel: (share of new customers, repeat-purchase multiplier, monthly spend per 1k custs)
    "Organic Search": (0.28, 1.00, 0),
    "Paid Search": (0.22, 0.90, 9500),
    "Social Media": (0.18, 0.70, 7000),
    "Email": (0.10, 1.40, 1200),
    "Referral": (0.10, 1.30, 2500),
    "Direct": (0.12, 1.20, 0),
}

REGIONS = {"North": 0.22, "South": 0.27, "East": 0.20, "West": 0.19, "Central": 0.12}
SEGMENTS = {"Consumer": 0.78, "Small Business": 0.22}

# Relative demand by calendar month (Nov/Dec peak, Jan/Feb slump)
SEASONALITY = {1: 0.80, 2: 0.78, 3: 0.90, 4: 0.92, 5: 0.95, 6: 0.93,
               7: 0.90, 8: 0.95, 9: 1.00, 10: 1.05, 11: 1.45, 12: 1.30}

PAYMENT_METHODS = ["Credit Card", "Debit Card", "PayPal", "Bank Transfer", "Gift Card"]
PAYMENT_P = [0.42, 0.25, 0.22, 0.07, 0.04]
DEVICES = ["Mobile", "Desktop", "Tablet"]
DEVICE_P = [0.58, 0.34, 0.08]


def make_products(rng: np.random.Generator) -> pd.DataFrame:
    rows, pid = [], 1
    for cat, (n, plo, phi, mlo, mhi, _) in CATEGORIES.items():
        prices = np.round(np.exp(rng.uniform(np.log(plo), np.log(phi), n)), 2)
        margins = rng.uniform(mlo, mhi, n)
        for price, margin in zip(prices, margins):
            rows.append({
                "product_id": f"P{pid:04d}",
                "product_name": f"{cat.split()[0]} Item {pid}",
                "category": cat,
                "unit_price": price,
                "unit_cost": round(price * (1 - margin), 2),
            })
            pid += 1
    return pd.DataFrame(rows)


def make_customers(rng: np.random.Generator) -> pd.DataFrame:
    # Signups grow over time (business is scaling): weight later days more.
    days = pd.date_range(START, END, freq="D")
    w = np.linspace(0.6, 1.4, len(days))
    w = w * np.array([SEASONALITY[d.month] for d in days])
    w /= w.sum()
    signup = rng.choice(days, size=N_CUSTOMERS, p=w)

    ch_names = list(CHANNELS)
    ch_p = np.array([CHANNELS[c][0] for c in ch_names])
    return pd.DataFrame({
        "customer_id": [f"C{i:05d}" for i in range(1, N_CUSTOMERS + 1)],
        "signup_date": pd.to_datetime(signup),
        "region": rng.choice(list(REGIONS), N_CUSTOMERS, p=list(REGIONS.values())),
        "segment": rng.choice(list(SEGMENTS), N_CUSTOMERS, p=list(SEGMENTS.values())),
        "acquisition_channel": rng.choice(ch_names, N_CUSTOMERS, p=ch_p),
        "age_group": rng.choice(["18-24", "25-34", "35-44", "45-54", "55+"],
                                N_CUSTOMERS, p=[0.14, 0.31, 0.27, 0.18, 0.10]),
    })


def make_orders(rng: np.random.Generator, customers: pd.DataFrame,
                products: pd.DataFrame):
    prod_by_cat = {c: g for c, g in products.groupby("category")}
    cats = list(CATEGORIES)
    cat_p = np.array([0.20, 0.24, 0.20, 0.13, 0.13, 0.10])
    ret_rate = {c: v[5] for c, v in CATEGORIES.items()}
    max_season = max(SEASONALITY.values())

    order_rows, item_rows = [], []
    oid = 1

    for cust in customers.itertuples(index=False):
        # ~12% of signups never buy
        if rng.random() < 0.12:
            continue
        mult = CHANNELS[cust.acquisition_channel][1]
        mult *= 1.25 if cust.segment == "Small Business" else 1.0

        # first order shortly after signup
        t = cust.signup_date + pd.Timedelta(days=int(rng.exponential(4)))
        order_dates = [t]
        # Repeat purchases: geometric number of follow-ups, exponential gaps
        n_repeat = rng.poisson(1.5 * mult)
        for _ in range(n_repeat):
            gap = rng.exponential(75 / mult) + 7
            t = t + pd.Timedelta(days=float(gap))
            # seasonal thinning: off-peak orders are sometimes dropped
            if rng.random() > SEASONALITY[t.month] / max_season * 1.1:
                continue
            order_dates.append(t)

        for d in order_dates:
            d = d.normalize()
            if d > END:
                continue
            # discounts spike in Nov (Black Friday) and Jan (clearance)
            if d.month == 11:
                disc = rng.choice([0, 10, 20, 30], p=[0.15, 0.25, 0.35, 0.25])
            elif d.month == 1:
                disc = rng.choice([0, 10, 20], p=[0.45, 0.30, 0.25])
            else:
                disc = rng.choice([0, 5, 10, 15], p=[0.62, 0.15, 0.15, 0.08])

            n_lines = rng.choice([1, 2, 3, 4], p=[0.52, 0.28, 0.13, 0.07])
            line_cats = rng.choice(cats, size=n_lines, p=cat_p)
            order_returned = False
            for cat in line_cats:
                prod = prod_by_cat[cat].sample(1, random_state=int(rng.integers(1e9))).iloc[0]
                qty = int(rng.choice([1, 2, 3], p=[0.74, 0.20, 0.06]))
                # returns are more likely on heavy discounts
                p_ret = min(ret_rate[cat] * (1 + disc / 40), 0.45)
                if rng.random() < p_ret:
                    order_returned = True
                item_rows.append({
                    "order_id": f"O{oid:06d}",
                    "product_id": prod.product_id,
                    "quantity": qty,
                    "unit_price": prod.unit_price,
                    "discount_pct": int(disc),
                })

            status = "Completed"
            r = rng.random()
            if r < 0.03:
                status = "Cancelled"
            elif order_returned:
                status = "Returned"

            order_rows.append({
                "order_id": f"O{oid:06d}",
                "customer_id": cust.customer_id,
                "order_date": d,
                "status": status,
                "payment_method": rng.choice(PAYMENT_METHODS, p=PAYMENT_P),
                "device": rng.choice(DEVICES, p=DEVICE_P),
                "shipping_fee": float(rng.choice([0, 4.99, 7.99], p=[0.45, 0.35, 0.20])),
            })
            oid += 1

    return pd.DataFrame(order_rows), pd.DataFrame(item_rows)


def make_marketing_spend(rng: np.random.Generator, customers: pd.DataFrame) -> pd.DataFrame:
    """Monthly spend per channel, driven by acquisitions so CAC is plausible."""
    c = customers.copy()
    c["month"] = c["signup_date"].dt.to_period("M").dt.to_timestamp()
    acq = c.groupby(["month", "acquisition_channel"]).size().rename("n").reset_index()
    rows = []
    cac_target = {"Paid Search": 24, "Social Media": 31, "Email": 6,
                  "Referral": 12, "Organic Search": 0, "Direct": 0}
    for r in acq.itertuples(index=False):
        base = cac_target[r.acquisition_channel] * r.n
        spend = base * rng.uniform(0.85, 1.2) if base else 0.0
        rows.append({"month": r.month, "channel": r.acquisition_channel,
                     "marketing_spend": round(spend, 2)})
    return pd.DataFrame(rows)


def inject_dirt(rng, customers, orders):
    """Add realistic data-quality issues that the cleaning step must fix."""
    cu, od = customers.copy(), orders.copy()

    # --- customers: inconsistent casing / whitespace in region, missing channel, duplicates
    idx = rng.choice(cu.index, int(0.06 * len(cu)), replace=False)
    cu.loc[idx, "region"] = cu.loc[idx, "region"].str.upper()
    idx = rng.choice(cu.index, int(0.04 * len(cu)), replace=False)
    cu.loc[idx, "region"] = " " + cu.loc[idx, "region"].str.lower() + " "
    idx = rng.choice(cu.index, int(0.025 * len(cu)), replace=False)
    cu.loc[idx, "acquisition_channel"] = np.nan
    idx = rng.choice(cu.index, int(0.01 * len(cu)), replace=False)
    cu.loc[idx, "age_group"] = np.nan
    cu = pd.concat([cu, cu.sample(25, random_state=1)], ignore_index=True)

    # --- orders: mixed date formats, status casing, missing payment, exact duplicates
    od["order_date"] = od["order_date"].dt.strftime("%Y-%m-%d")
    idx = rng.choice(od.index, int(0.03 * len(od)), replace=False)
    od.loc[idx, "order_date"] = pd.to_datetime(od.loc[idx, "order_date"]).dt.strftime("%d-%b-%Y")
    idx = rng.choice(od.index, int(0.02 * len(od)), replace=False)
    od.loc[idx, "status"] = od.loc[idx, "status"].str.lower()
    idx = rng.choice(od.index, int(0.015 * len(od)), replace=False)
    od.loc[idx, "payment_method"] = np.nan
    od = pd.concat([od, od.sample(int(0.005 * len(od)), random_state=2)], ignore_index=True)
    return cu, od


def main(seed: int = 42) -> None:
    rng = np.random.default_rng(seed)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    products = make_products(rng)
    customers = make_customers(rng)
    orders, items = make_orders(rng, customers, products)
    spend = make_marketing_spend(rng, customers)

    # some item-level anomalies: a few zero/negative quantities and an outlier price
    bad = rng.choice(items.index, 12, replace=False)
    items.loc[bad[:8], "quantity"] = 0
    items.loc[bad[8:11], "quantity"] = -1
    items.loc[bad[11], "unit_price"] = 99999.0

    customers_dirty, orders_dirty = inject_dirt(rng, customers, orders)

    products.to_csv(RAW_DIR / "products.csv", index=False)
    customers_dirty.to_csv(RAW_DIR / "customers.csv", index=False)
    orders_dirty.to_csv(RAW_DIR / "orders.csv", index=False)
    items.to_csv(RAW_DIR / "order_items.csv", index=False)
    spend.to_csv(RAW_DIR / "marketing_spend.csv", index=False)

    print(f"customers:       {len(customers_dirty):>8,}")
    print(f"products:        {len(products):>8,}")
    print(f"orders:          {len(orders_dirty):>8,}")
    print(f"order_items:     {len(items):>8,}")
    print(f"marketing_spend: {len(spend):>8,}")
    print(f"Saved to {RAW_DIR}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    main(ap.parse_args().seed)
