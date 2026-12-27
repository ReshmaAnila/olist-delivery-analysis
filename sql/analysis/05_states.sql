SELECT c.customer_state AS state, COUNT(*) AS delivered_orders,
       COUNT(*) FILTER (WHERE f.is_late) AS late_orders,
       ROUND(100.0 * AVG(f.is_late::INT), 1) AS late_pct,
       ROUND(AVG(f.review_score), 2) AS average_review
FROM fact_orders f JOIN dim_customer c USING (customer_key)
WHERE f.is_delivered
GROUP BY state HAVING COUNT(*) >= 300 ORDER BY late_pct DESC;
