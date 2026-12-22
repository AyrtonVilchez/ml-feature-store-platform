
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

import numpy as np

from src.data_generation.config import (
    CATEGORY_DISTRIBUTION,
    MAX_ITEMS_PER_ORDER,
    MIN_ITEMS_PER_ORDER,
    PRODUCTS_OUTPUT_DIR,
    RANDOM_SEED,
    SYNTHETIC_DATA_DIR,
)


PREFERENCE_INFLUENCE = 0.85
EXPLORATION_INFLUENCE = 0.15
DISCOUNT_PROBABILITY = 0.30

CENT = Decimal("0.01")


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def load_products():
    products_by_category = defaultdict(list)

    with (
        PRODUCTS_OUTPUT_DIR / "products.csv"
    ).open(encoding="utf-8", newline="") as file:

        for product in csv.DictReader(file):
            products_by_category[
                product["category_id"]
            ].append({
                "product_id": product["product_id"],
                "price": Decimal(product["price"]),
            })

    return products_by_category


def load_customer_preferences():
    preferences = defaultdict(dict)

    preference_file = (
        SYNTHETIC_DATA_DIR
        / "_metadata"
        / "customer_preferences.csv"
    )

    with preference_file.open(
        encoding="utf-8", newline=""
    ) as file:

        for row in csv.DictReader(file):
            preferences[row["customer_id"]][
                row["category_id"]
            ] = float(row["preference_weight"])

    return preferences


def select_product_lines(
    customer_id,
    products_by_category,
    preferences,
    rng,
):
    categories = list(CATEGORY_DISTRIBUTION.keys())

    base_probabilities = np.array([
        CATEGORY_DISTRIBUTION[category]
        for category in categories
    ], dtype=float)

    customer_weights = preferences.get(customer_id, {})

    preference_probabilities = np.array([
        customer_weights.get(category, 0.0)
        for category in categories
    ], dtype=float)

    if preference_probabilities.sum() == 0:
        preference_probabilities = base_probabilities.copy()

    preference_probabilities /= preference_probabilities.sum()

    category_probabilities = (
        PREFERENCE_INFLUENCE * preference_probabilities
        + EXPLORATION_INFLUENCE * base_probabilities
    )

    category_probabilities /= category_probabilities.sum()

    available_products = {
        category: products_by_category[category]
        for category in categories
        if products_by_category.get(category)
    }

    available_categories = [
        category for category in categories
        if category in available_products
    ]

    category_probabilities = np.array([
        category_probabilities[categories.index(category)]
        for category in available_categories
    ])

    category_probabilities /= category_probabilities.sum()

    number_of_lines = int(
        rng.integers(
            MIN_ITEMS_PER_ORDER,
            MAX_ITEMS_PER_ORDER + 1,
        )
    )

    selected_categories = rng.choice(
        available_categories,
        size=number_of_lines,
        replace=True,
        p=category_probabilities,
    )

    selected_products = []
    used_product_ids = set()

    for category in selected_categories:
        candidates = [
            product
            for product in available_products[category]
            if product["product_id"] not in used_product_ids
        ]

        if not candidates:
            candidates = [
                product
                for product_list in available_products.values()
                for product in product_list
                if product["product_id"] not in used_product_ids
            ]

        product = candidates[
            int(rng.integers(0, len(candidates)))
        ]

        used_product_ids.add(product["product_id"])
        selected_products.append(product)

    return selected_products


def generate_order_items():
    rng = np.random.default_rng(RANDOM_SEED + 300)

    products_by_category = load_products()
    preferences = load_customer_preferences()

    output_dir = SYNTHETIC_DATA_DIR / "order_items"
    output_dir.mkdir(parents=True, exist_ok=True)

    orders_file = SYNTHETIC_DATA_DIR / "orders" / "orders.csv"
    items_file = output_dir / "order_items.csv"

    updated_orders_file = orders_file.with_suffix(".tmp")

    item_fields = [
        "order_item_id",
        "order_id",
        "product_id",
        "quantity",
        "unit_price",
        "discount_amount",
    ]

    order_fields = [
        "order_id",
        "customer_id",
        "order_date",
        "order_status",
        "total_amount",
        "currency_code",
    ]

    item_count = 0

    with (
        orders_file.open(encoding="utf-8", newline="") as source,
        updated_orders_file.open(
            "w", encoding="utf-8", newline=""
        ) as updated_file,
        items_file.open(
            "w", encoding="utf-8", newline=""
        ) as item_file,
    ):
        order_reader = csv.DictReader(source)

        order_writer = csv.DictWriter(
            updated_file,
            fieldnames=order_fields,
        )
        order_writer.writeheader()

        item_writer = csv.DictWriter(
            item_file,
            fieldnames=item_fields,
        )
        item_writer.writeheader()

        for order in order_reader:
            selected_products = select_product_lines(
                order["customer_id"],
                products_by_category,
                preferences,
                rng,
            )

            order_total = Decimal("0.00")

            for product in selected_products:
                quantity = int(rng.integers(1, 4))

                unit_price = product["price"]
                gross_amount = money(
                    unit_price * quantity
                )

                if rng.random() < DISCOUNT_PROBABILITY:
                    discount_rate = Decimal(
                        str(rng.uniform(0.01, 0.20))
                    )

                    discount_amount = money(
                        gross_amount * discount_rate
                    )
                else:
                    discount_amount = Decimal("0.00")

                net_amount = money(
                    gross_amount - discount_amount
                )

                if discount_amount > gross_amount:
                    raise ValueError("Invalid discount.")

                item_count += 1
                order_total += net_amount

                item_writer.writerow({
                    "order_item_id": f"ITEM{item_count:08d}",
                    "order_id": order["order_id"],
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "unit_price": f"{unit_price:.2f}",
                    "discount_amount": f"{discount_amount:.2f}",
                })

            order["total_amount"] = f"{money(order_total):.2f}"
            order_writer.writerow(order)

    # Replace original orders only after successful generation.
    updated_orders_file.replace(orders_file)

    print(f"Order Items generated: {item_count:,}")
    print(f"Orders updated: {250_000:,}")
    print(f"Output: {items_file}")


if __name__ == "__main__":
    generate_order_items()
