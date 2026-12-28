-- =============================================================================
-- Star-schema style warehouse for the e-commerce analytics project (SQLite)
--   dim_customers, dim_products, fact_orders, fact_order_items, marketing_spend
--   vw_sales  : one reporting view that every analysis query builds on
--
-- Metric definitions (used consistently across all queries):
--   net_revenue  = line value after discount, COMPLETED orders only
--                  (returned orders are refunded, cancelled orders never ship;
--                   shipping fees are excluded)
--   gross_profit = net_revenue - COGS, COMPLETED orders only
-- =============================================================================
DROP VIEW  IF EXISTS vw_sales;
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_customers;
DROP TABLE IF EXISTS dim_products;
DROP TABLE IF EXISTS marketing_spend;

CREATE TABLE dim_customers (
    customer_id          TEXT PRIMARY KEY,
    signup_date          TEXT NOT NULL,
    region               TEXT,
    segment              TEXT,
    acquisition_channel  TEXT,
    age_group            TEXT
);

CREATE TABLE dim_products (
    product_id    TEXT PRIMARY KEY,
    product_name  TEXT,
    category      TEXT,
    unit_price    REAL,
    unit_cost     REAL
);

CREATE TABLE fact_orders (
    order_id        TEXT PRIMARY KEY,
    customer_id     TEXT NOT NULL REFERENCES dim_customers(customer_id),
    order_date      TEXT NOT NULL,
    status          TEXT NOT NULL CHECK (status IN ('Completed','Returned','Cancelled')),
    payment_method  TEXT,
    device          TEXT,
    shipping_fee    REAL
);

CREATE TABLE fact_order_items (
    order_id         TEXT NOT NULL REFERENCES fact_orders(order_id),
    product_id       TEXT NOT NULL REFERENCES dim_products(product_id),
    quantity         INTEGER NOT NULL CHECK (quantity > 0),
    unit_price       REAL,
    discount_pct     INTEGER,
    gross_amount     REAL,
    discount_amount  REAL,
    net_amount       REAL,
    cogs             REAL
);

CREATE TABLE marketing_spend (
    month            TEXT NOT NULL,
    channel          TEXT NOT NULL,
    marketing_spend  REAL
);

CREATE INDEX idx_orders_customer ON fact_orders(customer_id);
CREATE INDEX idx_orders_date     ON fact_orders(order_date);
CREATE INDEX idx_items_order     ON fact_order_items(order_id);
CREATE INDEX idx_items_product   ON fact_order_items(product_id);

CREATE VIEW vw_sales AS
SELECT
    oi.order_id,
    o.customer_id,
    o.order_date,
    strftime('%Y-%m', o.order_date)            AS order_month,
    o.status,
    o.payment_method,
    o.device,
    oi.product_id,
    p.product_name,
    p.category,
    oi.quantity,
    oi.unit_price,
    oi.discount_pct,
    oi.gross_amount,
    oi.discount_amount,
    oi.net_amount,
    oi.cogs,
    c.region,
    c.segment,
    c.acquisition_channel,
    c.age_group,
    c.signup_date,
    CASE WHEN o.status = 'Completed' THEN oi.net_amount            ELSE 0 END AS net_revenue,
    CASE WHEN o.status = 'Completed' THEN oi.net_amount - oi.cogs  ELSE 0 END AS gross_profit
FROM fact_order_items oi
JOIN fact_orders    o ON o.order_id    = oi.order_id
JOIN dim_customers  c ON c.customer_id = o.customer_id
JOIN dim_products   p ON p.product_id  = oi.product_id;
