-- When an order was late, had the seller already missed the dispatch deadline?
SELECT late_reason, COUNT(*) AS late_orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
       ROUND(AVG(review_score), 2) AS average_review
FROM fact_orders WHERE is_late GROUP BY late_reason ORDER BY late_orders DESC;
