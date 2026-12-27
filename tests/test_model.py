"""Small made-up orders that check the model handles the awkward cases."""
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from build import build_model, check


def order(id, customer, status="delivered", arrived="2018-01-10", sent="2018-01-03"):
    t = pd.Timestamp
    return dict(order_id=id, customer_id=customer, order_status=status,
                order_purchase_timestamp=t("2018-01-01"), order_approved_at=t("2018-01-01"),
                order_delivered_carrier_date=t(sent), order_delivered_customer_date=t(arrived),
                order_estimated_delivery_date=t("2018-01-10"))


@pytest.fixture
def con():
    con = duckdb.connect()
    tables = {
        # c1 and c2 are the same person. The id changes with each order.
        "customers": [dict(customer_id=f"c{i}", customer_unique_id=u, customer_state="SP")
                      for i, u in [(1, "A"), (2, "A"), (3, "B"), (4, "C")]],
        "orders": [order("o1", "c1", arrived="2018-01-10 23:00"), order("o2", "c2", arrived="2018-01-15"),
                   order("o3", "c3", arrived="2018-01-15", sent="2018-01-08"),
                   order("o4", "c4", status="canceled", arrived=None)],
        "items": [dict(order_id=o, order_item_id=n, product_id="p1", seller_id="s1",
                       shipping_limit_date=pd.Timestamp("2018-01-05"), price=10.0, freight_value=1.0)
                  for o, n in [("o1", 1), ("o1", 2), ("o2", 1), ("o3", 1), ("o4", 1)]],
        "reviews": [dict(order_id="o1", review_score=5), dict(order_id="o1", review_score=3)],
        "products": [dict(product_id="p1", product_category_name=None)],
        "translation": [dict(product_category_name="x", product_category_name_english="y")],
        "sellers": [dict(seller_id="s1", seller_state="SP")],
    }
    for name, rows in tables.items():
        con.register(f"{name}_df", pd.DataFrame(rows))
        con.execute(f"CREATE TABLE {name} AS SELECT * FROM {name}_df")
    build_model(con)
    return con


def facts(con):
    return con.execute("SELECT * FROM fact_orders").df().set_index("order_id")


def test_nothing_is_lost_or_repeated(con):
    check(con)


def test_same_person_is_counted_once(con):
    assert con.execute("SELECT COUNT(*) FROM dim_customer").fetchone()[0] == 3


def test_arriving_on_the_promised_day_is_not_late(con):
    assert facts(con)["is_late"].to_dict() == {"o1": False, "o2": True, "o3": True, "o4": False}


def test_late_reason_depends_on_dispatch(con):
    reasons = facts(con)["late_reason"]
    assert reasons["o2"] == "Seller was on time"
    assert reasons["o3"] == "Seller sent it late"


def test_two_reviews_do_not_repeat_the_order(con):
    row = facts(con).loc["o1"]
    assert row["review_score"] == 4 and row["revenue"] == 20


def test_cancelled_orders_are_not_sales(con):
    assert not facts(con).loc["o4", "is_valid_sale"]
