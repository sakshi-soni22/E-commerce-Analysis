-- 09 | Revenue and AOV by region and customer segment
-- Skills: GROUP BY multiple dimensions, order-level then aggregate (avoids double counting AOV)
WITH order_level AS (
    SELECT order_id, region, segment,
           SUM(net_revenue) AS rev
    FROM vw_sales
    WHERE status = 'Completed'
    GROUP BY order_id, region, segment
)
SELECT region, segment,
       COUNT(*)              AS completed_orders,
       ROUND(SUM(rev), 0)    AS net_revenue,
       ROUND(AVG(rev), 2)    AS avg_order_value
FROM order_level
GROUP BY region, segment
ORDER BY region, segment;
