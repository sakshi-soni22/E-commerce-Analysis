-- 05 | Monthly cohort retention
-- Business question: Of customers who first bought in month X, what % come back in month X+n?
-- Cohort = month of the customer's first completed order.
-- Skills: multi-step CTEs, date arithmetic, window function for cohort size
WITH completed AS (
    SELECT DISTINCT customer_id, order_month
    FROM vw_sales
    WHERE status = 'Completed'
),
first_order AS (
    SELECT customer_id, MIN(order_month) AS cohort_month
    FROM completed
    GROUP BY customer_id
),
activity AS (
    SELECT f.cohort_month,
           c.customer_id,
           (CAST(substr(c.order_month, 1, 4) AS INTEGER) - CAST(substr(f.cohort_month, 1, 4) AS INTEGER)) * 12
         + (CAST(substr(c.order_month, 6, 2) AS INTEGER) - CAST(substr(f.cohort_month, 6, 2) AS INTEGER)) AS months_since_first
    FROM completed c
    JOIN first_order f USING (customer_id)
)
SELECT cohort_month,
       months_since_first,
       COUNT(DISTINCT customer_id)                                            AS active_customers,
       MAX(COUNT(DISTINCT customer_id)) OVER (PARTITION BY cohort_month)      AS cohort_size,
       ROUND(100.0 * COUNT(DISTINCT customer_id)
             / MAX(COUNT(DISTINCT customer_id)) OVER (PARTITION BY cohort_month), 1) AS retention_pct
FROM activity
GROUP BY cohort_month, months_since_first
ORDER BY cohort_month, months_since_first;
