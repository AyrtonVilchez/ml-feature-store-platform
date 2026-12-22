
import csv
from datetime import date, timedelta

import numpy as np
from faker import Faker

from src.data_generation.config import (
    CUSTOMERS_COUNT,
    CUSTOMER_SEGMENT_DISTRIBUTION,
    CUSTOMER_STATUS_DISTRIBUTION,
    CUSTOMERS_OUTPUT_DIR,
    END_DATE,
    RANDOM_SEED,
    START_DATE,
)


def generate_customers() -> None:
    rng = np.random.default_rng(RANDOM_SEED)
    fake = Faker("en_US")
    Faker.seed(RANDOM_SEED)

    CUSTOMERS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    start_date = date.fromisoformat(START_DATE)
    end_date = date.fromisoformat(END_DATE)
    date_range = (end_date - start_date).days

    # Generate exact segment counts.
    segments = []

    for segment, percentage in CUSTOMER_SEGMENT_DISTRIBUTION.items():
        count = round(CUSTOMERS_COUNT * percentage)
        segments.extend([segment] * count)

    segments = np.array(segments, dtype=object)

    if len(segments) != CUSTOMERS_COUNT:
        raise ValueError("Customer segment counts do not match target.")

    rng.shuffle(segments)

    # Generate customer statuses.
    status_labels = list(CUSTOMER_STATUS_DISTRIBUTION.keys())
    status_probabilities = list(CUSTOMER_STATUS_DISTRIBUTION.values())

    statuses = rng.choice(
        status_labels,
        size=CUSTOMERS_COUNT,
        p=status_probabilities,
    )

    countries = [
        "United States",
        "Canada",
        "United Kingdom",
        "Australia",
        "Germany",
        "France",
        "Spain",
        "Mexico",
        "Brazil",
        "Peru",
    ]

    country_probabilities = [
        0.30, 0.12, 0.10, 0.08, 0.08,
        0.07, 0.07, 0.06, 0.06, 0.06,
    ]

    output_file = CUSTOMERS_OUTPUT_DIR / "customers.csv"

    fieldnames = [
        "customer_id",
        "first_name",
        "last_name",
        "email",
        "registration_date",
        "country",
        "status",
        "customer_segment",
    ]

    with output_file.open(
        mode="w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for index in range(CUSTOMERS_COUNT):
            customer_id = f"CUST{index + 1:06d}"

            registration_offset = int(
                rng.integers(0, date_range + 1)
            )

            registration_date = (
                start_date + timedelta(days=registration_offset)
            )

            first_name = fake.first_name()
            last_name = fake.last_name()

            writer.writerow({
                "customer_id": customer_id,
                "first_name": first_name,
                "last_name": last_name,
                "email": f"{customer_id.lower()}@example.com",
                "registration_date": registration_date.isoformat(),
                "country": rng.choice(
                    countries,
                    p=country_probabilities,
                ),
                "status": statuses[index],
                "customer_segment": segments[index],
            })

    print(f"Customers generated: {CUSTOMERS_COUNT:,}")
    print(f"Output: {output_file}")


if __name__ == "__main__":
    generate_customers()
