
import csv
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

import numpy as np

from src.data_generation.config import (
    CUSTOMERS_OUTPUT_DIR,
    ORDERS_COUNT,
    RANDOM_SEED,
    START_DATE,
    END_DATE,
    SYNTHETIC_DATA_DIR,
)


CUSTOMER_ORDER_DISTRIBUTION = {
    "Frequent": 0.45,
    "Regular": 0.35,
    "Occasional": 0.17,
    "Inactive": 0.03,
}

ORDER_STATUS_DISTRIBUTION = {
    "completed": 0.80,
    "shipped": 0.08,
    "processing": 0.05,
    "cancelled": 0.05,
    "returned": 0.02,
}


def generate_orders() -> None:
    rng = np.random.default_rng(RANDOM_SEED + 200)

    customers_file = CUSTOMERS_OUTPUT_DIR / "customers.csv"
    output_dir = SYNTHETIC_DATA_DIR / "orders"
    output_dir.mkdir(parents=True, exist_ok=True)

    start_date = date.fromisoformat(START_DATE)
    end_date = date.fromisoformat(END_DATE)

    if start_date > end_date:
        raise ValueError("Invalid historical date range.")

    customers_by_segment = defaultdict(list)

    with customers_file.open(
        encoding="utf-8", newline=""
    ) as file:
        for customer in csv.DictReader(file):
            customers_by_segment[
                customer["customer_segment"]
            ].append(customer)

    status_labels = list(ORDER_STATUS_DISTRIBUTION)
    status_probabilities = list(
        ORDER_STATUS_DISTRIBUTION.values()
    )

    segment_counts = {
        segment: round(ORDERS_COUNT * percentage)
        for segment, percentage
        in CUSTOMER_ORDER_DISTRIBUTION.items()
    }

    if sum(segment_counts.values()) != ORDERS_COUNT:
        raise ValueError("Invalid segment order distribution.")

    output_file = output_dir / "orders.csv"

    fieldnames = [
        "order_id",
        "customer_id",
        "order_date",
        "order_status",
        "total_amount",
        "currency_code",
    ]

    with output_file.open(
        "w", encoding="utf-8", newline=""
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        order_index = 0

        for segment, order_count in segment_counts.items():
            customers = customers_by_segment[segment]

            if not customers:
                raise ValueError(
                    f"No customers found for {segment}"
                )

            # Lognormal weights create different order
            # frequencies among customers in the same segment.
            customer_weights = rng.lognormal(
                mean=0.0,
                sigma=0.8,
                size=len(customers),
            )
            customer_weights /= customer_weights.sum()

            selected_indices = rng.choice(
                len(customers),
                size=order_count,
                replace=True,
                p=customer_weights,
            )

            for customer_index in selected_indices:
                customer = customers[int(customer_index)]

                registration_date = date.fromisoformat(
                    customer["registration_date"]
                )

                earliest_date = max(
                    start_date,
                    registration_date,
                )

                available_days = (
                    end_date - earliest_date
                ).days

                day_offset = int(
                    rng.integers(0, available_days + 1)
                )

                order_day = (
                    earliest_date
                    + timedelta(days=day_offset)
                )

                seconds = int(rng.integers(0, 86400))

                order_timestamp = (
                    datetime.combine(order_day, datetime.min.time())
                    + timedelta(seconds=seconds)
                ).replace(tzinfo=timezone.utc)

                status = rng.choice(
                    status_labels,
                    p=status_probabilities,
                )

                order_index += 1

                writer.writerow({
                    "order_id": f"ORD{order_index:07d}",
                    "customer_id": customer["customer_id"],
                    "order_date": order_timestamp.isoformat(),
                    "order_status": status,
                    "total_amount": "0.00",
                    "currency_code": "USD",
                })

    if order_index != ORDERS_COUNT:
        raise ValueError("Incorrect order count.")

    print(f"Orders generated: {order_index:,}")
    print(f"Output: {output_file}")


if __name__ == "__main__":
    generate_orders()
