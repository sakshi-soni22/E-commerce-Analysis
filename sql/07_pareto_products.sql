-- 07 | Pareto (80/20) analysis of products
-- Business question: How concentrated is revenue? Which products can we cut or protect?
-- Skills: running total with SUM() OVER, ranking
WITH prod AS (
    SELECT product_id, product_name, category,
           SUM(net_revenue) AS net_revenue
    FROM vw_sales
    GROUP BY product_id, product_name, category
),
ranked AS (
    SELECT *,
           RANK() OVER (ORDER BY net_revenue DESC)                          AS revenue_rank,
           SUM(net_revenue) OVER (ORDER BY net_revenue DESC
                                  ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_revenue,
           SUM(net_revenue) OVER ()                                          AS total_revenue
    FROM prod
)
SELECT product_id, product_name, category,
       ROUND(net_revenue, 0)                              AS net_revenue,
       revenue_rank,
       ROUND(100.0 * running_revenue / total_revenue, 1)  AS cumulative_revenue_pct,
       CASE WHEN 100.0 * running_revenue / total_revenue <= 80 THEN 'A (top 80%)'
            WHEN 100.0 * running_revenue / total_revenue <= 95 THEN 'B (next 15%)'
            ELSE 'C (last 5%)' END                        AS abc_class
FROM ranked
ORDER BY revenue_rank;
