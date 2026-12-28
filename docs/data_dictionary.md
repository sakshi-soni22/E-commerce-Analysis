# Data Dictionary

All tables are in `data/processed/` (cleaned) and the SQLite warehouse `data/warehouse.db`.

## dim_customers
| Column | Type | Description |
|---|---|---|
| customer_id | text (PK) | e.g. `C00042` |
| signup_date | date | Account creation date |
| region | text | North, South, East, West, Central, Unknown |
| segment | text | Consumer or Small Business |
| acquisition_channel | text | Organic Search, Paid Search, Social Media, Email, Referral, Direct, Unknown |
| age_group | text | 18-24 … 55+, Unknown |

## dim_products
| Column | Type | Description |
|---|---|---|
| product_id | text (PK) | e.g. `P0023` |
| product_name | text | Display name |
| category | text | 6 categories |
| unit_price | real | Catalogue price |
| unit_cost | real | Cost of goods per unit |

## fact_orders  (one row per order)
| Column | Type | Description |
|---|---|---|
| order_id | text (PK) | e.g. `O000123` |
| customer_id | text (FK) | → dim_customers |
| order_date | date | |
| status | text | Completed, Returned, Cancelled |
| payment_method | text | Credit Card, Debit Card, PayPal, Bank Transfer, Gift Card, Unknown |
| device | text | Mobile, Desktop, Tablet |
| shipping_fee | real | Not included in revenue |

## fact_order_items  (one row per order line)
| Column | Type | Description |
|---|---|---|
| order_id | text (FK) | → fact_orders |
| product_id | text (FK) | → dim_products |
| quantity | int | > 0 after cleaning |
| unit_price | real | Price charged per unit |
| discount_pct | int | 0–30 |
| gross_amount | real | quantity × unit_price |
| discount_amount | real | gross_amount × discount_pct / 100 |
| net_amount | real | gross_amount − discount_amount |
| cogs | real | quantity × unit_cost |

## marketing_spend
| Column | Type | Description |
|---|---|---|
| month | text `YYYY-MM` | |
| channel | text | Matches `acquisition_channel` |
| marketing_spend | real | Spend in the month |

## vw_sales  (reporting view; use this for analysis)
Line-item grain, joins all tables, adds:
- `net_revenue` = `net_amount` if order is **Completed**, else 0
- `gross_profit` = `net_amount − cogs` if order is **Completed**, else 0
- `order_month` = `YYYY-MM`

## Raw data issues injected (and how they're fixed)
See `reports/data_quality_log.csv` after running the pipeline.
