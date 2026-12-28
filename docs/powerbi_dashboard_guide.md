# Power BI / Tableau Dashboard Guide

The folder `powerbi_exports/` contains flat, tidy tables ready to import.
Build the dashboard yourself and add a screenshot to the README — it is the single best upgrade to this project.

## Data model (Power BI)
Import `fact_sales.csv`, `dim_customers.csv`, `dim_products.csv`, `customer_rfm.csv`.
Create relationships (many-to-one, single direction):
- `fact_sales[customer_id]` → `dim_customers[customer_id]`
- `fact_sales[product_id]`  → `dim_products[product_id]`
- `customer_rfm[customer_id]` → `dim_customers[customer_id]`

Add a Date table: `Calendar = CALENDARAUTO()` and relate it to `fact_sales[order_date]`.

## Core DAX measures
```DAX
Net Revenue   = SUM ( fact_sales[net_revenue] )
Gross Profit  = SUM ( fact_sales[gross_profit] )
Gross Margin %= DIVIDE ( [Gross Profit], [Net Revenue] )

Completed Orders =
CALCULATE ( DISTINCTCOUNT ( fact_sales[order_id] ), fact_sales[status] = "Completed" )

AOV = DIVIDE ( [Net Revenue], [Completed Orders] )

Return Rate % =
DIVIDE (
    CALCULATE ( DISTINCTCOUNT ( fact_sales[order_id] ), fact_sales[status] = "Returned" ),
    CALCULATE ( DISTINCTCOUNT ( fact_sales[order_id] ), fact_sales[status] <> "Cancelled" )
)

Revenue LY = CALCULATE ( [Net Revenue], SAMEPERIODLASTYEAR ( 'Calendar'[Date] ) )
YoY Growth % = DIVIDE ( [Net Revenue] - [Revenue LY], [Revenue LY] )
```

## Suggested pages
1. **Executive overview** – KPI cards (Revenue, Gross Profit, Margin %, AOV, Return Rate), monthly trend line, revenue by category, slicers for year/region/segment.
2. **Customers** – RFM segment treemap, cohort heatmap (matrix from `cohort_retention.csv`), repeat rate by channel.
3. **Marketing** – CAC, ROAS and GP ÷ CAC by channel (`channel_efficiency.csv`).
4. **Product & pricing** – Pareto chart, discount band vs margin, category return rate.

## Design tips
Max 4–6 visuals per page, one colour for "good" and one for "bad", titles that state the insight ("Social Media returns only 1.7x its CAC"), and always show the metric definition in a tooltip.
