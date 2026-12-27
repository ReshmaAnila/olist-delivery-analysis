-- Where would a conversation with a seller help most?
-- Only counts late orders where the seller missed the dispatch deadline.
WITH per_order AS (
    SELECT seller_key, order_key, SUM(revenue) AS revenue, BOOL_OR(is_late) AS is_late,
           BOOL_OR(COALESCE(late_reason = 'Seller sent it late', FALSE)) AS seller_late
    FROM fact_order_items WHERE is_delivered GROUP BY seller_key, order_key
),
sellers AS (
    SELECT seller_key, COUNT(*) AS orders, COUNT(*) FILTER (WHERE seller_late) AS late_from_seller,
           SUM(revenue) AS revenue
    FROM per_order GROUP BY seller_key
)
SELECT RANK() OVER (ORDER BY late_from_seller DESC) AS rank, seller_key, orders, late_from_seller,
       ROUND(100.0 * late_from_seller / orders, 1) AS late_from_seller_pct, ROUND(revenue) AS revenue_brl,
       ROUND(100.0 * SUM(late_from_seller) OVER (ORDER BY late_from_seller DESC, seller_key)
             / SUM(late_from_seller) OVER (), 1) AS running_share_pct
FROM sellers ORDER BY late_from_seller DESC, seller_key LIMIT 100;
