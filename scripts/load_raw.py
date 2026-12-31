"""Load the Olist CSVs into the `raw` schema and check that no rows were lost.

Usage: python scripts/load_raw.py [--data-dir FOLDER]
The CSVs are read from data/raw unless another folder is given.

Safe to rerun: each table is emptied and reloaded. Everything happens in one
transaction, so if any row count is wrong, nothing is changed in the database.
"""

import argparse
import csv
import os
import sys
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# olist_geolocation_dataset.csv is left out on purpose: no model needs it.
TABLES = {
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "product_category_name_translation": "product_category_name_translation.csv",
}


def open_csv(path):
    # utf-8-sig removes the hidden byte-order mark at the start of the translation file.
    return open(path, newline="", encoding="utf-8-sig")


def read_header_and_count(path):
    """Count parsed rows, not lines: some review comments contain line breaks."""
    with open_csv(path) as f:
        reader = csv.reader(f)
        header = next(reader)
        return header, sum(1 for _ in reader)


def load_table(cur, table, path, header):
    """Load one CSV as delivered. Every column is text; staging does the casting."""
    target = sql.Identifier("raw", table)
    columns = sql.SQL(", ").join(sql.SQL("{} text").format(sql.Identifier(c)) for c in header)
    cur.execute(sql.SQL("create table if not exists {} ({})").format(target, columns))
    # Truncate instead of drop, so dbt views built on the table keep working.
    cur.execute(sql.SQL("truncate {}").format(target))
    copy = sql.SQL("copy {} from stdin with (format csv, header match)").format(target)
    with open_csv(path) as f:
        cur.copy_expert(copy, f)
    cur.execute(sql.SQL("select count(*) from {}").format(target))
    return cur.fetchone()[0]


def parse_args():
    parser = argparse.ArgumentParser(description="Load the Olist CSVs into the raw schema.")
    parser.add_argument("--data-dir", type=Path, default=RAW_DIR, help="folder with the CSVs (default: data/raw)")
    return parser.parse_args()


def main():
    data_dir = parse_args().data_dir
    missing = [name for name in TABLES.values() if not (data_dir / name).is_file()]
    if missing:
        sys.exit(f"Missing in {data_dir}: {', '.join(missing)}")

    load_dotenv(PROJECT_ROOT / ".env")
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=os.environ.get("POSTGRES_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
    conn.set_client_encoding("UTF8")

    mismatches = []
    try:
        with conn, conn.cursor() as cur:  # commits at the end, rolls back on any error
            cur.execute("create schema if not exists raw")
            print(f"{'table':<36}{'csv rows':>10}{'db rows':>10}  result")
            for table, filename in TABLES.items():
                path = data_dir / filename
                header, csv_rows = read_header_and_count(path)
                db_rows = load_table(cur, table, path, header)
                ok = csv_rows == db_rows
                print(f"{table:<36}{csv_rows:>10}{db_rows:>10}  {'ok' if ok else 'MISMATCH'}")
                if not ok:
                    mismatches.append(table)
            if mismatches:
                conn.rollback()
    finally:
        conn.close()

    if mismatches:
        sys.exit(f"Row counts differ for: {', '.join(mismatches)}. Nothing was saved.")
    print("All row counts match.")


if __name__ == "__main__":
    main()
