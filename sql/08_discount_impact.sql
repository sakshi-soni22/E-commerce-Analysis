-- 08 | Does discounting pay off?
-- Business question: What do deeper discounts do to margin and returns?
-- Grouped at line-item level; returned_value_pct = value of returned lines / value of non-cancelled lines.
SELECT
    CASE WHEN discount_pct = 0  THEN '0%'
         WHEN discount_pct <= 10 THEN '1-10%'
         WHEN discount_pct <= 20 THEN '11-20%'
         ELSE '21-30%' END                                                   AS discount_band,
    COUNT(*)                                                                 AS line_items,
    ROUND(SUM(net_revenue), 0)                                               AS net_revenue,
    ROUND(100.0 * SUM(gross_profit) / SUM(net_revenue), 1)                   AS gross_margin_pct,
    ROUND(100.0 * SUM(CASE WHEN status = 'Returned' THEN net_amount ELSE 0 END)
                / SUM(CASE WHEN status <> 'Cancelled' THEN net_amount ELSE 0 END), 1) AS returned_value_pct,
    ROUND(AVG(net_amount), 2)                                                AS avg_line_value
FROM vw_sales
GROUP BY discount_band
ORDER BY MIN(discount_pct);
