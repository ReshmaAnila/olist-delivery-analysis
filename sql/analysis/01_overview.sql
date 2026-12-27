SELECT COUNT(*) FILTER (WHERE is_valid_sale) AS orders,
       ROUND(SUM(revenue) FILTER (WHERE is_valid_sale)) AS revenue_brl,
       ROUND(SUM(revenue) FILTER (WHERE is_valid_sale)
             / COUNT(*) FILTER (WHERE is_valid_sale), 2) AS average_order_brl,
       ROUND(100.0 * COUNT(*) FILTER (WHERE is_late) / COUNT(*) FILTER (WHERE is_delivered), 1) AS late_pct,
       ROUND(AVG(review_score), 2) AS average_review
FROM fact_orders;
