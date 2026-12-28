"""
Run the analysis: pull results from the SQL layer, test two hypotheses,
draw the charts used in the report, and export BI-ready tables.

    python src/analysis.py

Outputs
    reports/figures/*.png        charts used in reports/business_report.md
    reports/metrics.json         key numbers (single source of truth for the report)
    powerbi_exports/*.csv        tidy tables for Power BI / Tableau / Excel
"""
from __future__ import annotations

import json

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

from db import ROOT, get_conn, run_sql_file

FIG = ROOT / "reports" / "figures"
EXPORT = ROOT / "powerbi_exports"
FIG.mkdir(parents=True, exist_ok=True)
EXPORT.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------------- style
sns.set_theme(style="whitegrid", context="notebook")
PRIMARY, ACCENT, GOOD, BAD, GREY = "#2F5D8C", "#E07A2F", "#3C8D5A", "#C0392B", "#9AA5B1"
plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 160, "axes.titleweight": "bold",
                     "axes.titlesize": 13, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved {name}")


def money(x, _=None) -> str:
    return f"${x/1000:,.0f}k" if abs(x) >= 1000 else f"${x:,.0f}"


# ----------------------------------------------------------------------------- charts
def chart_monthly(monthly: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(11, 4.8))
    x = np.arange(len(monthly))
    ax.bar(x, monthly["net_revenue"], color=PRIMARY, alpha=0.85, label="Net revenue")
    ax.plot(x, monthly["gross_profit"], color=ACCENT, marker="o", lw=2, label="Gross profit")
    ax.set_xticks(x)
    ax.set_xticklabels(monthly["order_month"], rotation=60, ha="right", fontsize=8)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(money))
    ax.set_title("Monthly net revenue and gross profit (Nov peak, Jan-Feb trough)")
    ax.legend(frameon=False)
    for m in ("2024-11", "2025-11"):
        if m in set(monthly["order_month"]):
            i = monthly.index[monthly["order_month"] == m][0]
            ax.annotate("Black Friday\nseason", (i, monthly.loc[i, "net_revenue"]),
                        xytext=(i - 2.8, monthly["net_revenue"].max() * 0.93),
                        fontsize=8, arrowprops=dict(arrowstyle="->", color=GREY))
    save(fig, "01_monthly_trend.png")


def chart_category(cat: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    c = cat.sort_values("net_revenue")
    axes[0].barh(c["category"], c["net_revenue"], color=PRIMARY)
    axes[0].xaxis.set_major_formatter(mtick.FuncFormatter(money))
    axes[0].set_title("Net revenue by category")
    for i, v in enumerate(c["net_revenue"]):
        axes[0].text(v, i, f"  {c['revenue_share_pct'].iloc[i]:.0f}%", va="center", fontsize=9)

    axes[1].scatter(c["gross_margin_pct"], c["returned_value_pct"],
                    s=c["net_revenue"] / 600, color=ACCENT, alpha=0.75, edgecolor="white")
    for _, r in c.iterrows():
        axes[1].annotate(r["category"], (r["gross_margin_pct"], r["returned_value_pct"]),
                         xytext=(6, 6), textcoords="offset points", fontsize=8)
    axes[1].set_xlabel("Gross margin %")
    axes[1].set_ylabel("Returned value % (bubble = revenue)")
    axes[1].set_title("Margin vs return exposure")
    axes[1].set_xlim(10, 70)
    save(fig, "02_category_margin_returns.png")


def chart_channels(ch: pd.DataFrame) -> None:
    ch = ch[ch["channel"] != "Unknown"].sort_values("gross_profit_per_customer")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4))
    colors = [GOOD if v >= ch["repeat_rate_pct"].median() else GREY for v in ch["repeat_rate_pct"]]
    axes[0].barh(ch["channel"], ch["gross_profit_per_customer"], color=colors)
    axes[0].set_title("Gross profit per buying customer ($)")
    for i, v in enumerate(ch["gross_profit_per_customer"]):
        axes[0].text(v, i, f" ${v:,.0f}", va="center", fontsize=9)

    paid = ch[ch["cac"] > 0].sort_values("cac").reset_index(drop=True)
    xi = np.arange(len(paid))
    w = 0.38
    axes[1].bar(xi - w / 2, paid["cac"], width=w, color=BAD, alpha=0.85, label="CAC")
    axes[1].bar(xi + w / 2, paid["gross_profit_per_customer"], width=w, color=GOOD, label="Gross profit / customer")
    axes[1].set_xticks(xi)
    axes[1].set_xticklabels(paid["channel"])
    axes[1].set_title("Paid channels: acquisition cost vs profit earned ($)")
    axes[1].legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
    axes[1].set_ylim(0, paid["gross_profit_per_customer"].max() * 1.2)
    for i, (c, g) in enumerate(zip(paid["cac"], paid["gross_profit_per_customer"])):
        axes[1].text(i, max(c, g) + 2, f"{g / c:.1f}x", ha="center", fontsize=9, fontweight="bold")
    axes[0].grid(axis="y", visible=False)
    fig.text(0.01, -0.02, "Green bars on the left = above-median repeat-purchase rate.", fontsize=8, color="#555")
    save(fig, "03_channel_efficiency.png")


def chart_cohort(cohort: pd.DataFrame) -> None:
    piv = cohort.pivot(index="cohort_month", columns="months_since_first", values="retention_pct")
    piv = piv.loc[:, 1:12]
    fig, ax = plt.subplots(figsize=(11, 7))
    sns.heatmap(piv, cmap="Blues", annot=True, fmt=".0f", annot_kws={"fontsize": 7},
                linewidths=0.4, cbar_kws={"label": "% of cohort active"}, vmax=20, ax=ax)
    ax.grid(False)
    ax.set_title("Cohort retention: % of first-order cohort that buys again in month N")
    ax.set_xlabel("Months since first order")
    ax.set_ylabel("Cohort (month of first order)")
    save(fig, "04_cohort_retention.png")


def chart_rfm(seg: pd.DataFrame) -> None:
    seg = seg.sort_values("revenue_share_pct")
    fig, ax = plt.subplots(figsize=(10, 4.4))
    y = np.arange(len(seg))
    ax.barh(y + 0.2, seg["customer_share_pct"], height=0.38, color=GREY, label="% of customers")
    ax.barh(y - 0.2, seg["revenue_share_pct"], height=0.38, color=PRIMARY, label="% of revenue")
    ax.set_yticks(y)
    ax.set_yticklabels(seg["segment"])
    ax.xaxis.set_major_formatter(mtick.PercentFormatter())
    ax.set_title("RFM segments: share of customers vs share of revenue")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "05_rfm_segments.png")


def chart_pareto(par: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.4))
    x = par["revenue_rank"]
    ax.bar(x, par["net_revenue"], color=PRIMARY, alpha=0.85, width=1.0)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(money))
    ax.set_xlabel("Product rank by revenue")
    ax.set_ylabel("Net revenue")
    ax2 = ax.twinx()
    ax2.plot(x, par["cumulative_revenue_pct"], color=ACCENT, lw=2)
    ax2.axhline(80, color=GREY, ls="--", lw=1)
    ax2.set_ylim(0, 105)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.grid(False)
    n80 = int((par["cumulative_revenue_pct"] <= 80).sum()) + 1
    ax2.annotate(f"{n80} products ({n80 / len(par):.0%} of catalogue)\ndrive 80% of revenue",
                 (n80, 80), xytext=(n80 + 25, 55), fontsize=9,
                 arrowprops=dict(arrowstyle="->", color=GREY))
    ax.set_title("Pareto: product revenue concentration")
    save(fig, "06_pareto_products.png")


def chart_discount(disc: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    ax.plot(disc["discount_band"], disc["gross_margin_pct"], marker="o", lw=2.5, color=GOOD, label="Gross margin %")
    ax.plot(disc["discount_band"], disc["returned_value_pct"], marker="s", lw=2.5, color=BAD, label="Returned value %")
    for _, r in disc.iterrows():
        ax.text(r["discount_band"], r["gross_margin_pct"] + 1.5, f"{r['gross_margin_pct']:.0f}%", ha="center", fontsize=9, color=GOOD)
        ax.text(r["discount_band"], r["returned_value_pct"] + 1.5, f"{r['returned_value_pct']:.0f}%", ha="center", fontsize=9, color=BAD)
    ax.set_xlabel("Discount depth")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax.set_title("Deeper discounts: margin collapses, returns rise")
    ax.legend(frameon=False)
    ax.set_ylim(0, 42)
    save(fig, "07_discount_impact.png")


# ----------------------------------------------------------------------------- hypothesis tests
def two_prop_test(success_a, n_a, success_b, n_b) -> dict:
    table = np.array([[success_a, n_a - success_a], [success_b, n_b - success_b]])
    chi2, p, _, _ = stats.chi2_contingency(table, correction=False)
    return {"rate_a": success_a / n_a, "rate_b": success_b / n_b, "n_a": int(n_a), "n_b": int(n_b),
            "chi2": float(chi2), "p_value": float(p)}


def run_tests(conn) -> dict:
    # Test 1: are discounted orders returned more often?  (order level, excl. cancelled)
    o = pd.read_sql_query("""
        SELECT order_id, MAX(discount_pct) AS disc, MAX(status = 'Returned') AS ret
        FROM vw_sales WHERE status <> 'Cancelled' GROUP BY order_id""", conn)
    disc, full = o[o["disc"] > 0], o[o["disc"] == 0]
    t1 = two_prop_test(disc["ret"].sum(), len(disc), full["ret"].sum(), len(full))

    # Test 2: do Email-acquired customers repeat more than Social-acquired?
    c = pd.read_sql_query("""
        SELECT customer_id, acquisition_channel AS ch,
               COUNT(DISTINCT CASE WHEN status='Completed' THEN order_id END) AS n
        FROM vw_sales GROUP BY customer_id, acquisition_channel HAVING n >= 1""", conn)
    em, so = c[c["ch"] == "Email"], c[c["ch"] == "Social Media"]
    t2 = two_prop_test((em["n"] >= 2).sum(), len(em), (so["n"] >= 2).sum(), len(so))
    return {"discount_vs_return": t1, "email_vs_social_repeat": t2}


# ----------------------------------------------------------------------------- main
def main() -> None:
    conn = get_conn()

    kpi = run_sql_file("01_kpi_overview.sql", conn).iloc[0].to_dict()
    monthly = run_sql_file("02_monthly_trend.sql", conn)
    cat = run_sql_file("03_category_profitability.sql", conn)
    ch = run_sql_file("04_channel_efficiency.sql", conn)
    cohort = run_sql_file("05_cohort_retention.sql", conn)
    rfm = run_sql_file("06_rfm_segmentation.sql", conn)
    par = run_sql_file("07_pareto_products.sql", conn)
    disc = run_sql_file("08_discount_impact.sql", conn)

    # RFM segment summary
    seg = (rfm.groupby("segment")
              .agg(customers=("customer_id", "count"), revenue=("monetary", "sum"),
                   avg_recency_days=("recency_days", "mean"),
                   avg_orders=("frequency", "mean"), avg_spend=("monetary", "mean"))
              .reset_index())
    seg["customer_share_pct"] = 100 * seg["customers"] / seg["customers"].sum()
    seg["revenue_share_pct"] = 100 * seg["revenue"] / seg["revenue"].sum()
    seg = seg.round(1).sort_values("revenue", ascending=False)
    seg.to_csv(ROOT / "reports" / "sql_outputs" / "06b_rfm_segment_summary.csv", index=False)

    print("Drawing charts ...")
    chart_monthly(monthly)
    chart_category(cat)
    chart_channels(ch)
    chart_cohort(cohort)
    chart_rfm(seg)
    chart_pareto(par)
    chart_discount(disc)

    tests = run_tests(conn)

    # Derived headline numbers for the report
    m = monthly.copy()
    m["year"] = m["order_month"].str[:4]
    yr = m.groupby("year")["net_revenue"].sum()
    peak = m.loc[m["net_revenue"].idxmax()]
    n80 = int((par["cumulative_revenue_pct"] <= 80).sum()) + 1
    m25 = cohort[cohort["months_since_first"] == 1]["retention_pct"].mean()
    metrics = {
        "kpi": kpi,
        "revenue_2024": float(yr["2024"]), "revenue_2025": float(yr["2025"]),
        "yoy_growth_pct": float(100 * (yr["2025"] / yr["2024"] - 1)),
        "peak_month": peak["order_month"], "peak_month_revenue": float(peak["net_revenue"]),
        "products_for_80pct_revenue": n80, "catalogue_size": int(len(par)),
        "avg_month1_retention_pct": float(m25),
        "tests": tests,
    }
    (ROOT / "reports" / "metrics.json").write_text(json.dumps(metrics, indent=2, default=float))

    # ---- BI exports (flat tables ready for Power BI / Tableau)
    pd.read_sql_query("SELECT * FROM vw_sales", conn).to_csv(EXPORT / "fact_sales.csv", index=False)
    pd.read_sql_query("SELECT * FROM dim_customers", conn).to_csv(EXPORT / "dim_customers.csv", index=False)
    pd.read_sql_query("SELECT * FROM dim_products", conn).to_csv(EXPORT / "dim_products.csv", index=False)
    rfm.to_csv(EXPORT / "customer_rfm.csv", index=False)
    monthly.to_csv(EXPORT / "monthly_kpis.csv", index=False)
    ch.to_csv(EXPORT / "channel_efficiency.csv", index=False)
    cohort.to_csv(EXPORT / "cohort_retention.csv", index=False)
    print(f"BI exports -> {EXPORT}")

    print("\n--- Hypothesis tests ---")
    for k, v in tests.items():
        print(f"{k}: {v['rate_a']:.1%} vs {v['rate_b']:.1%}  (chi2={v['chi2']:.1f}, p={v['p_value']:.2g})")
    print("\n--- RFM segment summary ---")
    print(seg.to_string(index=False))
    print("\n--- Metrics ---")
    print(json.dumps({k: v for k, v in metrics.items() if k != "tests"}, indent=2, default=float))
    conn.close()


if __name__ == "__main__":
    main()
