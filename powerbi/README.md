# Power BI report

Work in progress. These are the measures and steps for building it.

## Set up the model

1. Run `python src/build.py --powerbi`, then load the six files in `powerbi/data` with Get data > Text/CSV.
2. In Model view, create these relationships. Each one goes from one (left) to many (right), with a single filter direction.

| From | To |
|---|---|
| `dim_date[date]` | `fact_orders[order_date]` |
| `dim_date[date]` | `fact_order_items[order_date]` |
| `dim_customer[customer_key]` | `fact_orders[customer_key]` |
| `dim_customer[customer_key]` | `fact_order_items[customer_key]` |
| `dim_product[product_key]` | `fact_order_items[product_key]` |
| `dim_seller[seller_key]` | `fact_order_items[seller_key]` |

3. Delete any other relationships Power BI adds, especially one between the two fact tables.
4. Mark `dim_date` as the date table, and sort `month_name` by `month_sort`.
5. Add the measures from [`measures.dax`](measures.dax) and load `theme.json` from View > Themes.

## Check the numbers first

| Measure | Should be |
|---|---:|
| Orders | 98,207 |
| Revenue | 13,494,401 |
| Average Order Value | 137.41 |
| Late % | 6.8% |
| Average Review | 4.09 |
| Late %, March 2018 | 19.0% |

## Pages

1. Overview: the main figures and the monthly trend. Filter to `is_full_month`.
2. Delivery: late % by state, and by reason.
3. Customers: review score by days late.
4. Sellers: ranked by Late From Seller, with drill-through to one seller.
