SELECT d.month_sort, d.month_name, COUNT(*) FILTER (WHERE f.is_valid_sale) AS orders,
       ROUND(SUM(f.revenue) FILTER (WHERE f.is_valid_sale)) AS revenue_brl,
       ROUND(100.0 * COUNT(*) FILTER (WHERE f.is_late) / COUNT(*) FILTER (WHERE f.is_delivered), 1) AS late_pct
FROM fact_orders f JOIN dim_date d ON d.date = f.order_date
WHERE d.is_full_month
GROUP BY d.month_sort, d.month_name ORDER BY d.month_sort;
