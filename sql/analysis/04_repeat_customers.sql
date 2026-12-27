-- Do customers come back after a late first order?
-- Everyone gets the same 180 days after delivery, so older customers have no advantage.
WITH numbered AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_key ORDER BY order_date, order_key) AS n
    FROM fact_orders WHERE is_valid_sale
),
first_orders AS (
    SELECT * FROM numbered
    WHERE n = 1 AND is_delivered AND delivered_date + 180 <= DATE '2018-08-31'
)
SELECT CASE WHEN f.is_late THEN 'First order late' ELSE 'First order on time' END AS first_order,
       COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE EXISTS (
           SELECT 1 FROM fact_orders o
           WHERE o.customer_key = f.customer_key AND o.is_valid_sale
             AND o.order_date > f.delivered_date AND o.order_date <= f.delivered_date + 180
       )) AS came_back,
       ROUND(100.0 * came_back / COUNT(*), 2) AS came_back_pct
FROM first_orders f
GROUP BY f.is_late ORDER BY f.is_late;
