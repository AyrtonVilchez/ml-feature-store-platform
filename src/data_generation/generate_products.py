
import csv

import numpy as np

from src.data_generation.config import (
    CATEGORY_DISTRIBUTION,
    PRODUCTS_COUNT,
    PRODUCTS_OUTPUT_DIR,
    PRODUCT_STATUS_DISTRIBUTION,
    RANDOM_SEED,
)


CATEGORY_PRICE_RANGES = {
    "Electronics": (15, 1500),
    "Fashion": (8, 400),
    "Home & Kitchen": (10, 800),
    "Sports & Outdoors": (10, 700),
    "Beauty & Personal Care": (5, 250),
    "Books": (5, 100),
    "Toys & Games": (5, 200),
    "Automotive": (10, 1000),
}


CATEGORY_PRODUCTS = {
    "Electronics": [
        "Wireless Headphones",
        "Smartphone",
        "Laptop",
        "Smartwatch",
        "Bluetooth Speaker",
    ],
    "Fashion": [
        "T-Shirt",
        "Jeans",
        "Jacket",
        "Sneakers",
        "Backpack",
    ],
    "Home & Kitchen": [
        "Coffee Maker",
        "Blender",
        "Cookware Set",
        "Desk Lamp",
        "Vacuum Cleaner",
    ],
    "Sports & Outdoors": [
        "Yoga Mat",
        "Running Shoes",
        "Camping Tent",
        "Fitness Tracker",
        "Dumbbell Set",
    ],
    "Beauty & Personal Care": [
        "Facial Cleanser",
        "Moisturizer",
        "Hair Dryer",
        "Perfume",
        "Electric Toothbrush",
    ],
    "Books": [
        "Technology Book",
        "Business Book",
        "Science Fiction Novel",
        "History Book",
        "Personal Development Book",
    ],
    "Toys & Games": [
        "Board Game",
        "Building Blocks",
        "Puzzle",
        "Remote Control Car",
        "Educational Toy",
    ],
    "Automotive": [
        "Car Charger",
        "Dash Camera",
        "Car Vacuum",
        "Phone Holder",
        "Emergency Kit",
    ],
}

BRANDS = [
    "NovaTech",
    "UrbanStyle",
    "HomeWorks",
    "ActivePro",
    "PureLife",
    "BrightIdeas",
    "PlayZone",
    "RoadMaster",
    "EverPlus",
    "NextGen",
]


def generate_weighted_categories(
    count: int,
    distribution: dict[str, float],
    rng: np.random.Generator,
) -> np.ndarray:

    categories = []

    for category, percentage in distribution.items():
        categories.extend([category] * round(count * percentage))

    if len(categories) != count:
        raise ValueError(
            "Category distribution does not match product count."
        )

    result = np.array(categories, dtype=object)
    rng.shuffle(result)

    return result


def generate_products() -> None:
    rng = np.random.default_rng(RANDOM_SEED)

    PRODUCTS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    categories = generate_weighted_categories(
        PRODUCTS_COUNT,
        CATEGORY_DISTRIBUTION,
        rng,
    )

    status_labels = list(PRODUCT_STATUS_DISTRIBUTION.keys())
    status_probabilities = list(
        PRODUCT_STATUS_DISTRIBUTION.values()
    )

    statuses = rng.choice(
        status_labels,
        size=PRODUCTS_COUNT,
        p=status_probabilities,
    )

    output_file = PRODUCTS_OUTPUT_DIR / "products.csv"

    fieldnames = [
        "product_id",
        "product_name",
        "category_id",
        "brand",
        "price",
        "status",
    ]

    with output_file.open(
        mode="w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for index in range(PRODUCTS_COUNT):
            category = categories[index]
            minimum_price, maximum_price = (
                CATEGORY_PRICE_RANGES[category]
            )

            # Log-normal prices with category-specific limits.
            midpoint = (minimum_price + maximum_price) / 2
            price = rng.lognormal(
                mean=np.log(midpoint),
                sigma=0.65,
            )

            price = float(
                np.clip(price, minimum_price, maximum_price)
            )

            product_options = CATEGORY_PRODUCTS[category]
            product_name = (
                f"{rng.choice(product_options)} "
                f"Model {index + 1:04d}"
            )

            writer.writerow({
                "product_id": f"PROD{index + 1:06d}",
                "product_name": product_name,
                "category_id": category,
                "brand": rng.choice(BRANDS),
                "price": f"{price:.2f}",
                "status": statuses[index],
            })

    print(f"Products generated: {PRODUCTS_COUNT:,}")
    print(f"Output: {output_file}")


if __name__ == "__main__":
    generate_products()
