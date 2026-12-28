-- 06 | RFM customer segmentation
-- Business question: Who are our best customers, and who is slipping away?
-- Snapshot date = day after the last order in the data.
-- Skills: NTILE() scoring, CASE-based business rules
WITH snapshot AS (
    SELECT date(MAX(order_date), '+1 day') AS snap FROM fact_orders
),
base AS (
    SELECT customer_id,
           CAST(julianday((SELECT snap FROM snapshot)) - julianday(MAX(order_date)) AS INTEGER) AS recency_days,
           COUNT(DISTINCT order_id)  AS frequency,
           ROUND(SUM(net_revenue), 2) AS monetary
    FROM vw_sales
    WHERE status = 'Completed'
    GROUP BY customer_id
),
scored AS (
    SELECT *,
           -- recency: lower days = better, so reverse ordering for the score
           NTILE(5) OVER (ORDER BY recency_days DESC)            AS r_score,
           -- frequency has many ties at 1-2 orders; rank first so NTILE spreads sensibly
           NTILE(5) OVER (ORDER BY frequency, monetary)          AS f_score,
           NTILE(5) OVER (ORDER BY monetary)                     AS m_score
    FROM base
)
SELECT customer_id, recency_days, frequency, monetary, r_score, f_score, m_score,
       CASE
           WHEN r_score >= 4 AND f_score >= 4                      THEN 'Champions'
           WHEN r_score >= 3 AND f_score >= 3                      THEN 'Loyal'
           WHEN r_score >= 4 AND f_score <= 2                      THEN 'New / Promising'
           WHEN r_score <= 2 AND f_score >= 4                      THEN 'At Risk (high value)'
           WHEN r_score <= 2 AND f_score <= 2                      THEN 'Lost / Hibernating'
           ELSE 'Needs Attention'
       END AS segment
FROM scored;
