# 🛒 E-commerce Sales & Customer Analytics

**An end-to-end Data / Business Analyst project:** raw messy data → cleaning → SQL warehouse → KPI, cohort, RFM and pricing analysis → statistical tests → business recommendations.

> **Business problem:** An online retailer grew fast over two years but leadership doesn't know *where profit is being made or lost*. Which categories, channels, customers and discount levels actually drive profit, and what should the team do next quarter?

📄 **Read the findings first:** [`reports/business_report.md`](reports/business_report.md) (written for a non-technical stakeholder)

---

## Key findings

| | |
|---|---|
| 📈 **Growth** | Net revenue **+71% YoY** ($483k → $828k); Dec 2025 was the best month ($110k) |
| 💸 **Discount leak** | 21–30% discounts earn a **3.7% margin** (vs 33.7% at full price). November revenue rose but gross profit fell to a 19% margin |
| 📣 **Channel efficiency** | Email returns **13x** its CAC in gross profit, Referral ~6x, Social Media only **1.7x** (repeat rate 62% vs 38%, p < 0.001) |
| 🔁 **Retention** | 49% of buyers repeat; ~16% of a cohort reorders in month 1, then it decays quickly |
| ⚠️ **Hidden risk** | 705 formerly high-value customers (**25% of revenue**) have been inactive for 12+ months |
| 🧩 **Concentration** | 58 of 145 products (40%) generate 80% of revenue; Electronics = 52% of revenue at an 18.7% margin |

![Monthly trend](reports/figures/01_monthly_trend.png)
![Channels](reports/figures/03_channel_efficiency.png)

---

## Skills demonstrated

| Area | What's in this repo |
|---|---|
| **SQL** | Star schema, reporting view, CTEs, window functions (`LAG`, `NTILE`, running `SUM() OVER`, `RANK`), cohort date arithmetic, conditional aggregation |
| **Python / pandas** | Reproducible pipeline, modular cleaning functions, unit tests, SQLite integration |
| **Data cleaning** | Mixed date formats, duplicates, inconsistent casing, missing values, orphan keys, outliers, with an **audit log** of every fix |
| **Business analytics** | KPI definitions, YoY/MoM growth, margin analysis, CAC / ROAS / LTV-to-CAC, cohort retention, RFM segmentation, Pareto/ABC |
| **Statistics** | Two-proportion χ² tests (discount → returns, Email vs Social repeat rate) with honest causal caveats |
| **Visualisation** | 7 publication-quality charts + BI-ready exports for Power BI / Tableau |
| **Communication** | Executive summary, insight-led chart titles, prioritised recommendations with evidence and effort |
| **Quality** | `pytest` suite incl. reconciliation tests (monthly revenue must sum to the headline KPI) |

---

## Project structure

```
ecommerce-analytics/
├── README.md
├── run_pipeline.py              # one command to run everything
├── requirements.txt
├── data/
│   ├── raw/                     # generated messy source tables
│   └── processed/               # cleaned tables
├── sql/
│   ├── 00_schema.sql            # tables, indexes, vw_sales reporting view
│   ├── 01_kpi_overview.sql
│   ├── 02_monthly_trend.sql     # MoM / YoY with LAG()
│   ├── 03_category_profitability.sql
│   ├── 04_channel_efficiency.sql  # CAC, ROAS, GP/CAC
│   ├── 05_cohort_retention.sql
│   ├── 06_rfm_segmentation.sql  # NTILE scoring
│   ├── 07_pareto_products.sql   # running totals / ABC
│   ├── 08_discount_impact.sql
│   └── 09_region_segment.sql
├── src/
│   ├── generate_data.py         # synthetic data with realistic patterns + injected dirt
│   ├── clean_data.py            # cleaning + data-quality log
│   ├── build_warehouse.py       # loads SQLite from cleaned CSVs
│   ├── run_sql.py               # executes all queries -> reports/sql_outputs/
│   ├── analysis.py              # charts, hypothesis tests, BI exports
│   └── db.py
├── tests/                       # pytest: cleaning logic + warehouse integrity
├── reports/
│   ├── business_report.md       # ← the deliverable
│   ├── figures/                 # PNG charts
│   ├── sql_outputs/             # query results as CSV
│   ├── data_quality_log.csv
│   └── metrics.json
├── powerbi_exports/             # flat tables for Power BI / Tableau
└── docs/
    ├── data_dictionary.md
    └── powerbi_dashboard_guide.md   # data model, DAX measures, page layout
```

---

## Quick start

```bash
git clone <your-repo-url>
cd ecommerce-analytics
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python run_pipeline.py        # generate → clean → warehouse → SQL → analysis (~10 s)
pytest -q                     # run tests
```

Run an individual SQL query yourself:

```bash
sqlite3 data/warehouse.db < sql/04_channel_efficiency.sql
```

The data is generated with a fixed seed, so results are reproducible. Change it with `python src/generate_data.py --seed 7`. (Numbers in the report correspond to seed 42.)

---

## Approach

1. **Generate data.** A synthetic generator encodes known business dynamics (seasonality, channel quality, discount-driven returns) plus deliberate data-quality problems. Public datasets are usually pre-cleaned; this one forces real wrangling.
2. **Clean & audit.** Each fix is logged to `reports/data_quality_log.csv` (rows affected, action taken).
3. **Model.** Cleaned tables are loaded into a star-schema SQLite warehouse; a single `vw_sales` view defines revenue/profit once so every query agrees.
4. **Analyse in SQL.** Nine queries, each tied to a business question in its header comment.
5. **Test & visualise.** Python draws charts, runs significance tests and exports BI-ready tables.
6. **Recommend.** Findings are turned into prioritised actions with evidence, impact and effort.

### Metric definitions
- **Net revenue** = line value after discount, **completed** orders only (returns refunded, cancellations never ship; shipping fees excluded)
- **Gross profit** = net revenue − COGS
- **CAC** = channel marketing spend ÷ customers with ≥1 completed order
- **Repeat rate** = customers with ≥2 completed orders ÷ customers with ≥1
- **RFM** = recency / frequency / monetary quintile scores (`NTILE(5)`), mapped to business segments

---

## Limitations (stated honestly)

- Data is **synthetic**; conclusions demonstrate the method, not a real company.
- Return status is **order-level**, so category return rates are slightly inflated for items often bought in mixed baskets.
- Discount ↔ return link is an **association**; recommended next step is an A/B test.
- 24-month window truncates the lifetime value of recent cohorts.

## Ideas to extend (great for interviews)

- Build the **Power BI / Tableau dashboard** from `powerbi_exports/` and add a screenshot here (guide in `docs/`)
- Forecast Q1 2026 revenue (seasonal ARIMA / Prophet)
- Churn propensity model using RFM features
- Streamlit app for interactive exploration
- Swap in a real dataset (e.g. Online Retail II, Olist) using the same pipeline structure

---

## Suggested résumé bullets

- Built an end-to-end analytics project on 10k orders / 6k customers: cleaned 7 classes of data-quality issues, modelled a SQLite star schema and wrote 9 analytical SQL queries (CTEs, window functions) covering KPIs, cohorts, RFM and Pareto analysis.
- Identified that 21–30% discounts yield a 3.7% gross margin and that Social Media returns 1.7x CAC vs 13x for Email; recommended a 20% discount cap and budget reallocation, supported by χ² tests (p < 0.001).
- Segmented customers with RFM and surfaced 705 high-value inactive customers representing 25% of revenue; proposed a win-back campaign sized at ~$160 revenue per reactivated order.
- Delivered a stakeholder-ready report, 7 charts and BI-ready data exports; covered the pipeline with automated reconciliation tests (pytest).

## License
MIT. Free to use and adapt.
