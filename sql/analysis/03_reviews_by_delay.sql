SELECT CASE WHEN days_past_promise <= 0 THEN 'On time or early'
            WHEN days_past_promise <= 3 THEN '1 to 3 days late'
            WHEN days_past_promise <= 7 THEN '4 to 7 days late'
            WHEN days_past_promise <= 14 THEN '8 to 14 days late'
            ELSE 'More than 14 days late' END AS delivery,
       COUNT(*) AS reviewed_orders, ROUND(AVG(review_score), 2) AS average_review,
       ROUND(100.0 * AVG((review_score <= 2)::INT), 1) AS one_or_two_star_pct
FROM fact_orders
WHERE is_delivered AND review_score IS NOT NULL
GROUP BY delivery ORDER BY MIN(days_past_promise);
