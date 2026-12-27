-- One row per order. Payments and items are never joined to each other, because an order
-- can have several of both and the join would count money more than once.
CREATE OR REPLACE TABLE fact_orders AS
WITH item_totals AS (
    SELECT order_id, SUM(price) AS revenue, SUM(freight_value) AS freight,
           -- With several sellers, the earliest dispatch deadline is used.
           MIN(shipping_limit_date) AS dispatch_deadline
    FROM items GROUP BY order_id
),
review AS (
    SELECT order_id, AVG(review_score) AS review_score FROM reviews GROUP BY order_id
)
SELECT ROW_NUMBER() OVER (ORDER BY o.order_id) AS order_key, o.order_id, c.customer_key,
       CAST(o.order_purchase_timestamp AS DATE) AS order_date, o.order_status,
       o.order_status NOT IN ('canceled', 'unavailable') AS is_valid_sale,
       COALESCE(i.revenue, 0) AS revenue, COALESCE(i.freight, 0) AS freight,
       o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AS is_delivered,
       CAST(o.order_delivered_customer_date AS DATE) AS delivered_date,
       DATE_DIFF('day', CAST(o.order_estimated_delivery_date AS DATE),
                 CAST(o.order_delivered_customer_date AS DATE)) AS days_past_promise,
       COALESCE(is_delivered AND days_past_promise > 0, FALSE) AS is_late,
       CASE WHEN NOT is_late THEN NULL
            WHEN o.order_delivered_carrier_date > i.dispatch_deadline THEN 'Seller sent it late'
            ELSE 'Seller was on time' END AS late_reason,
       r.review_score
FROM orders o
JOIN customers cu ON cu.customer_id = o.customer_id
JOIN dim_customer c ON c.customer_unique_id = cu.customer_unique_id
LEFT JOIN item_totals i ON i.order_id = o.order_id
LEFT JOIN review r ON r.order_id = o.order_id;

CREATE OR REPLACE TABLE fact_order_items AS
SELECT f.order_key, i.order_item_id AS item_number, f.order_date, f.customer_key,
       p.product_key, s.seller_key, i.price AS revenue, i.freight_value AS freight,
       f.is_valid_sale, f.is_delivered, f.is_late, f.late_reason, f.review_score
FROM items i
JOIN fact_orders f ON f.order_id = i.order_id
JOIN dim_product p ON p.product_id = i.product_id
JOIN dim_seller s ON s.seller_id = i.seller_id;
