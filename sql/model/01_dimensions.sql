-- customer_id changes with every order. customer_unique_id is the actual person.
CREATE OR REPLACE TABLE dim_customer AS
SELECT ROW_NUMBER() OVER (ORDER BY customer_unique_id) AS customer_key,
       customer_unique_id, MIN(customer_state) AS customer_state
FROM customers
GROUP BY customer_unique_id;

CREATE OR REPLACE TABLE dim_product AS
SELECT ROW_NUMBER() OVER (ORDER BY p.product_id) AS product_key, p.product_id,
       COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category
FROM products p
LEFT JOIN translation t ON t.product_category_name = p.product_category_name;

CREATE OR REPLACE TABLE dim_seller AS
SELECT ROW_NUMBER() OVER (ORDER BY seller_id) AS seller_key, seller_id, seller_state
FROM sellers;

CREATE OR REPLACE TABLE dim_date AS
SELECT CAST(d AS DATE) AS date, YEAR(d) AS year, MONTH(d) AS month,
       STRFTIME(d, '%b %Y') AS month_name, YEAR(d) * 100 + MONTH(d) AS month_sort,
       -- Outside these months there are too few orders to show a trend.
       d >= DATE '2017-01-01' AND d < DATE '2018-09-01' AS is_full_month
FROM GENERATE_SERIES(DATE '2016-01-01', DATE '2018-12-31', INTERVAL 1 DAY) AS s(d);
