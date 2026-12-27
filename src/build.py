"""Download Olist's data, build the star schema and run the analysis."""
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlretrieve

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"
FILES = {
    "customers": "olist_customers_dataset.csv", "items": "olist_order_items_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv", "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv", "sellers": "olist_sellers_dataset.csv",
    "translation": "product_category_name_translation.csv",
}
STAR = ["dim_customer", "dim_product", "dim_seller", "dim_date", "fact_orders", "fact_order_items"]


def download(url, path, tries=5):
    """Download a file, waiting and trying again if the site is busy."""
    for attempt in range(tries):
        try:
            urlretrieve(url, path)
            return
        except URLError:
            if attempt == tries - 1:
                raise
            time.sleep(5 * 2 ** attempt)


def run_folder(con, folder):
    for path in sorted((ROOT / "sql" / folder).glob("*.sql")):
        yield path.stem, con.execute(path.read_text(encoding="utf-8"))


def load(con):
    DATA.mkdir(exist_ok=True)
    for table, name in FILES.items():
        path = DATA / name
        if not path.exists():
            download(BASE + name, path)
        con.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv('{path}', header = true)")


def build_model(con):
    for _ in run_folder(con, "model"):
        pass


def check(con):
    """Stop if the model has lost or repeated anything."""
    one = lambda sql: con.execute(sql).fetchone()[0]
    assert one("SELECT COUNT(*) FROM fact_orders") == one("SELECT COUNT(*) FROM orders")
    assert one("SELECT COUNT(*) FROM fact_order_items") == one("SELECT COUNT(*) FROM items")
    for fact in ("fact_orders", "fact_order_items"):
        assert abs(one(f"SELECT SUM(revenue) FROM {fact}") - one("SELECT SUM(price) FROM items")) < 0.01


def main():
    con = duckdb.connect()
    load(con)
    build_model(con)
    check(con)
    (ROOT / "results").mkdir(exist_ok=True)
    for name, result in run_folder(con, "analysis"):
        df = result.df()
        df.to_csv(ROOT / "results" / f"{name}.csv", index=False)
        print(f"\n{name}\n{df.head(12).to_string(index=False)}")
    if "--powerbi" in sys.argv:
        out = ROOT / "powerbi" / "data"
        out.mkdir(parents=True, exist_ok=True)
        for table in STAR:
            # The long text ids are only needed to build the keys.
            ids = [c[0] for c in con.execute(f"DESCRIBE {table}").fetchall() if c[0].endswith("_id")]
            skip = f"EXCLUDE ({', '.join(ids)})" if ids else ""
            con.execute(f"COPY (SELECT * {skip} FROM {table}) TO '{out / table}.csv' (HEADER)")
        print(f"\nPower BI tables saved in {out}")


if __name__ == "__main__":
    main()
