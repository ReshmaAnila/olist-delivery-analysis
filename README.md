# Late Deliveries at an Online Marketplace

[![Tests](https://github.com/ReshmaAnila/olist-delivery-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/ReshmaAnila/olist-delivery-analysis/actions/workflows/tests.yml)

Olist is a Brazilian marketplace that published about 100,000 real orders from 2016 to 2018. This project uses them to look at late deliveries: how often they happen, what they do to customers, and who is responsible. It's written in SQL (DuckDB) and Python, with a star schema for Power BI.

## What the data shows

About 1 in 15 delivered orders arrived after the promised date. Those customers were much less happy. Reviews averaged 4.3 out of 5 when an order was on time, 3.3 when it was up to three days late, and about 2 or lower after that.

![Bar chart: average review falls from 4.3 for on-time orders to 3.3 at 1 to 3 days late, 2.1 at 4 to 7 days and 1.7 beyond a week](charts/reviews.png)

It would be easy to blame the sellers, but in 72% of late orders the seller had handed the parcel over on time. The delay came after that, or the promised date was too optimistic.

Late deliveries also came in bursts. November 2017 (12%), February 2018 (14%) and March 2018 (19%) were far above a normal month, which is usually under 8%.

![Line chart: late deliveries peak at 12% in November 2017, 14% in February 2018 and 19% in March 2018](charts/late_by_month.png)

Customers rarely came back, whether or not their order was late. Within 180 days, 1.8% returned after an on-time first order and 1.3% after a late one. Only 35 people are behind that second figure, so the difference is weak evidence.

## What Olist could do

- Give customers a more careful delivery date in busy periods, and in states such as Alagoas (21% late) and Maranhão (17.5%).
- Contact customers before the third late day, while the reviews are still recoverable.
- Talk to a short list of sellers. Of the late orders where the seller missed the dispatch deadline, 20 sellers account for more than a quarter.
- Look into why so few people order twice. That is a bigger question than late delivery.

## Things to watch out for in this data

- `customer_id` is new for every order. Counting repeat customers with it gives zero, so `customer_unique_id` is used.
- An order can have several items and several payments. Joining the two tables counts money more than once, so they are never joined here.
- Some orders have more than one review. They are averaged so the order isn't repeated.
- The first and last months have very few orders and are left out of the trend.
- Customer segmentation by how often people buy (RFM) wouldn't say much, because almost everyone bought once.

## The model

```mermaid
erDiagram
    dim_date ||--o{ fact_orders : "order date"
    dim_customer ||--o{ fact_orders : ""
    dim_date ||--o{ fact_order_items : "order date"
    dim_customer ||--o{ fact_order_items : ""
    dim_product ||--o{ fact_order_items : ""
    dim_seller ||--o{ fact_order_items : ""
```

There are two fact tables because delivery belongs to the order, while products and sellers belong to the item. The build stops if any order, item or revenue goes missing. The SQL is in [`sql/model`](sql/model) and [`sql/analysis`](sql/analysis).

The [`powerbi`](powerbi) folder has the measures and build steps. The report itself is still being made.

## Run it

```bash
pip install -r requirements.txt
python src/build.py            # downloads the data and runs everything
python src/build.py --powerbi  # also saves the tables for Power BI
python src/charts.py
```

For the tests: `pip install pytest`, then `pytest`.

## Limitations

- The data stops in 2018 and is a sample, so it doesn't describe Olist today.
- Lower reviews go with late delivery, but other problems with the same order could play a part too.
- When an order has several sellers, the earliest dispatch deadline is used and each seller is counted.
- Revenue is the item price without delivery charges, in Brazilian reais.

## Data

Published by Olist in [work-at-olist-data](https://github.com/olist/work-at-olist-data) under the MIT licence. The files are downloaded when you run the code and aren't stored here.
