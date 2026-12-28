-- 01 | Headline KPIs for the whole period
-- Business question: How is the business performing overall?
WITH order_level AS (
    SELECT order_id, customer_id, status,
           SUM(net_revenue)  AS rev,
           SUM(gross_profit) AS gp
    FROM vw_sales
    GROUP BY order_id, customer_id, status
),
cust AS (
    SELECT customer_id,
           SUM(status = 'Completed') AS completed_orders
    FROM order_level
    GROUP BY customer_id
)
SELECT
    COUNT(*)                                                         AS total_orders,
    SUM(status = 'Completed')                                        AS completed_orders,
    ROUND(SUM(rev), 2)                                               AS net_revenue,
    ROUND(SUM(gp), 2)                                                AS gross_profit,
    ROUND(100.0 * SUM(gp) / SUM(rev), 1)                             AS gross_margin_pct,
    ROUND(SUM(rev) / SUM(status = 'Completed'), 2)                   AS avg_order_value,
    ROUND(100.0 * SUM(status = 'Returned')  / SUM(status <> 'Cancelled'), 1) AS return_rate_pct,
    ROUND(100.0 * SUM(status = 'Cancelled') / COUNT(*), 1)           AS cancel_rate_pct,
    (SELECT COUNT(*) FROM cust WHERE completed_orders >= 1)          AS buying_customers,
    ROUND(100.0 * (SELECT COUNT(*) FROM cust WHERE completed_orders >= 2)
                / (SELECT COUNT(*) FROM cust WHERE completed_orders >= 1), 1) AS repeat_customer_pct
FROM order_level;
