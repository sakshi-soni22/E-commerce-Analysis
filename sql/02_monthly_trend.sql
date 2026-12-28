-- 02 | Monthly revenue with month-over-month and year-over-year growth
-- Skills: CTE, GROUP BY, LAG() window function
WITH monthly AS (
    SELECT order_month,
           COUNT(DISTINCT CASE WHEN status = 'Completed' THEN order_id END) AS completed_orders,
           ROUND(SUM(net_revenue), 2)  AS net_revenue,
           ROUND(SUM(gross_profit), 2) AS gross_profit
    FROM vw_sales
    GROUP BY order_month
)
SELECT order_month,
       completed_orders,
       net_revenue,
       gross_profit,
       ROUND(100.0 * (net_revenue - LAG(net_revenue, 1)  OVER (ORDER BY order_month))
                   / LAG(net_revenue, 1)  OVER (ORDER BY order_month), 1) AS mom_growth_pct,
       ROUND(100.0 * (net_revenue - LAG(net_revenue, 12) OVER (ORDER BY order_month))
                   / LAG(net_revenue, 12) OVER (ORDER BY order_month), 1) AS yoy_growth_pct
FROM monthly
ORDER BY order_month;
