
import csv

from src.data_generation.config import (
    CUSTOMERS_COUNT,
    PRODUCTS_COUNT,
    CUSTOMERS_OUTPUT_DIR,
    PRODUCTS_OUTPUT_DIR,
)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_customers_count_and_unique_ids():
    rows = read_csv(CUSTOMERS_OUTPUT_DIR / "customers.csv")

    assert len(rows) == CUSTOMERS_COUNT

    ids = [row["customer_id"] for row in rows]
    emails = [row["email"] for row in rows]

    assert len(ids) == len(set(ids))
    assert len(emails) == len(set(emails))


def test_customer_segments_distribution():
    rows = read_csv(CUSTOMERS_OUTPUT_DIR / "customers.csv")

    segments = {
        segment: sum(
            row["customer_segment"] == segment for row in rows
        )
        for segment in [
            "Frequent",
            "Regular",
            "Occasional",
            "Inactive",
        ]
    }

    assert segments == {
        "Frequent": 7500,
        "Regular": 17500,
        "Occasional": 15000,
        "Inactive": 10000,
    }


def test_products_count_and_unique_ids():
    rows = read_csv(PRODUCTS_OUTPUT_DIR / "products.csv")

    assert len(rows) == PRODUCTS_COUNT

    ids = [row["product_id"] for row in rows]

    assert len(ids) == len(set(ids))


def test_product_categories_distribution():
    rows = read_csv(PRODUCTS_OUTPUT_DIR / "products.csv")

    expected = {
        "Electronics": 1000,
        "Fashion": 1000,
        "Home & Kitchen": 750,
        "Sports & Outdoors": 600,
        "Beauty & Personal Care": 500,
        "Books": 400,
        "Toys & Games": 400,
        "Automotive": 350,
    }

    actual = {
        category: sum(
            row["category_id"] == category for row in rows
        )
        for category in expected
    }

    assert actual == expected


def test_product_prices_are_positive():
    rows = read_csv(PRODUCTS_OUTPUT_DIR / "products.csv")

    assert all(float(row["price"]) > 0 for row in rows)
