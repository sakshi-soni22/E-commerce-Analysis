-- 04 | Acquisition channel efficiency: CAC, ROAS, gross profit per customer
-- Business question: Where should the next marketing dollar go?
-- Denominator for CAC = customers who made at least one completed purchase.
-- Note: customers acquired late in the window have had less time to buy, so
--       "profit per customer" slightly understates long-run value for all channels.
WITH spend AS (
    SELECT channel, SUM(marketing_spend) AS total_spend
    FROM marketing_spend
    GROUP BY channel
),
cust_value AS (
    SELECT acquisition_channel                      AS channel,
           COUNT(DISTINCT CASE WHEN status = 'Completed' THEN customer_id END) AS buying_customers,
           SUM(net_revenue)                         AS net_revenue,
           SUM(gross_profit)                        AS gross_profit
    FROM vw_sales
    GROUP BY acquisition_channel
),
repeat_flag AS (
    SELECT acquisition_channel AS channel,
           SUM(n >= 2) * 1.0 / COUNT(*) AS repeat_rate
    FROM (
        SELECT acquisition_channel, customer_id,
               COUNT(DISTINCT CASE WHEN status = 'Completed' THEN order_id END) AS n
        FROM vw_sales
        GROUP BY acquisition_channel, customer_id
        HAVING n >= 1
    )
    GROUP BY acquisition_channel
)
SELECT
    v.channel,
    v.buying_customers,
    ROUND(COALESCE(s.total_spend, 0), 0)                            AS marketing_spend,
    ROUND(COALESCE(s.total_spend, 0) / v.buying_customers, 2)       AS cac,
    ROUND(v.net_revenue, 0)                                         AS net_revenue,
    CASE WHEN COALESCE(s.total_spend, 0) > 0
         THEN ROUND(v.net_revenue / s.total_spend, 2) END           AS roas,
    ROUND(v.gross_profit / v.buying_customers, 2)                   AS gross_profit_per_customer,
    CASE WHEN COALESCE(s.total_spend, 0) > 0
         THEN ROUND((v.gross_profit / v.buying_customers) / (s.total_spend / v.buying_customers), 2) END AS gp_to_cac_ratio,
    ROUND(100 * r.repeat_rate, 1)                                   AS repeat_rate_pct
FROM cust_value v
LEFT JOIN spend s       ON s.channel = v.channel
LEFT JOIN repeat_flag r ON r.channel = v.channel
ORDER BY gross_profit_per_customer DESC;
