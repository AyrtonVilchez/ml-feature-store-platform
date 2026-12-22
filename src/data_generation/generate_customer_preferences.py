
import csv

import numpy as np

from src.data_generation.config import (
    CUSTOMERS_COUNT,
    CUSTOMERS_OUTPUT_DIR,
    CATEGORY_DISTRIBUTION,
    RANDOM_SEED,
    SYNTHETIC_DATA_DIR,
)


OUTPUT_DIR = SYNTHETIC_DATA_DIR / "_metadata"


def generate_customer_preferences() -> None:
    rng = np.random.default_rng(RANDOM_SEED + 100)

    customers_file = CUSTOMERS_OUTPUT_DIR / "customers.csv"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    categories = list(CATEGORY_DISTRIBUTION.keys())
    category_probabilities = np.array(
        list(CATEGORY_DISTRIBUTION.values())
    )

    output_file = OUTPUT_DIR / "customer_preferences.csv"

    with customers_file.open(
        encoding="utf-8", newline=""
    ) as source, output_file.open(
        "w", encoding="utf-8", newline=""
    ) as target:

        reader = csv.DictReader(source)

        fieldnames = [
            "customer_id",
            "category_id",
            "preference_weight",
        ]

        writer = csv.DictWriter(
            target,
            fieldnames=fieldnames,
        )
        writer.writeheader()

        count = 0

        for customer in reader:
            number_of_categories = int(rng.integers(1, 4))

            selected_indices = rng.choice(
                len(categories),
                size=number_of_categories,
                replace=False,
                p=category_probabilities,
            )

            weights = rng.dirichlet(
                np.ones(number_of_categories) * 2
            )

            for index, weight in zip(
                selected_indices, weights
            ):
                writer.writerow({
                    "customer_id": customer["customer_id"],
                    "category_id": categories[index],
                    "preference_weight": f"{weight:.8f}",
                })

            count += 1

    if count != CUSTOMERS_COUNT:
        raise ValueError(
            f"Expected {CUSTOMERS_COUNT} customers, got {count}"
        )

    print(f"Customer profiles generated: {count:,}")
    print(f"Output: {output_file}")


if __name__ == "__main__":
    generate_customer_preferences()
