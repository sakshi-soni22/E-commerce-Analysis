-- 03 | Category performance: revenue, margin, return rate
-- Business question: Which categories make money, and which leak it through returns?
-- Return rate here is measured on line-item value so it is comparable across categories.
SELECT
    category,
    ROUND(SUM(net_revenue), 0)                                              AS net_revenue,
    ROUND(SUM(gross_profit), 0)                                             AS gross_profit,
    ROUND(100.0 * SUM(gross_profit) / SUM(net_revenue), 1)                  AS gross_margin_pct,
    ROUND(100.0 * SUM(net_revenue) / SUM(SUM(net_revenue)) OVER (), 1)      AS revenue_share_pct,
    ROUND(100.0 * SUM(CASE WHEN status = 'Returned'  THEN net_amount ELSE 0 END)
                / SUM(CASE WHEN status <> 'Cancelled' THEN net_amount ELSE 0 END), 1) AS returned_value_pct,
    ROUND(AVG(discount_pct), 1)                                             AS avg_discount_pct
FROM vw_sales
GROUP BY category
ORDER BY net_revenue DESC;
