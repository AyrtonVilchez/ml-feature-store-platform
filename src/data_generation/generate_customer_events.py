
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from src.data_generation.config import (
    CATEGORY_DISTRIBUTION,
    END_DATE,
    EVENT_BATCH_SIZE,
    EVENT_DISTRIBUTION,
    EXPLORATION_INFLUENCE,
    ANONYMOUS_EVENT_RATE,
    PREFERENCE_INFLUENCE,
    RANDOM_SEED,
    START_DATE,
    SYNTHETIC_DATA_DIR,
)


EVENT_CODES = {
    "product_view": 0,
    "product_search": 1,
    "add_to_cart": 2,
    "remove_from_cart": 3,
    "wishlist_add": 4,
    "purchase": 5,
}

CODE_TO_EVENT = {
    code: event
    for event, code in EVENT_CODES.items()
}

PRODUCT_REQUIRED_EVENTS = {
    "product_view",
    "add_to_cart",
    "remove_from_cart",
    "wishlist_add",
}


def load_customers():
    customers = []

    path = SYNTHETIC_DATA_DIR / "customers" / "customers.csv"

    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            registration = datetime.fromisoformat(
                row["registration_date"]
            ).replace(tzinfo=timezone.utc)

            customers.append({
                "customer_id": row["customer_id"],
                "registration_date": registration,
                "customer_segment": row["customer_segment"],
            })

    return customers


def load_products():
    products_by_category = {}

    path = SYNTHETIC_DATA_DIR / "products" / "products.csv"

    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            products_by_category.setdefault(
                row["category_id"], []
            ).append(row["product_id"])

    return products_by_category


def load_preferences():
    preferences = {}

    path = (
        SYNTHETIC_DATA_DIR
        / "_metadata"
        / "customer_preferences.csv"
    )

    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            customer_id = row["customer_id"]
            category = row["category_id"]
            weight = float(row["preference_weight"])

            preferences.setdefault(customer_id, {})[
                category
            ] = weight

    return preferences


def load_orders():
    path = SYNTHETIC_DATA_DIR / "orders" / "orders.csv"

    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def select_product(
    customer_id,
    categories,
    products_by_category,
    preferences,
    base_probabilities,
    rng,
):
    customer_preferences = preferences.get(customer_id, {})

    preference_probabilities = np.array([
        customer_preferences.get(category, 0.0)
        for category in categories
    ], dtype=float)

    if preference_probabilities.sum() == 0:
        preference_probabilities = base_probabilities.copy()

    preference_probabilities /= preference_probabilities.sum()

    probabilities = (
        PREFERENCE_INFLUENCE * preference_probabilities
        + EXPLORATION_INFLUENCE * base_probabilities
    )

    probabilities /= probabilities.sum()

    category = rng.choice(
        categories,
        p=probabilities,
    )

    return rng.choice(products_by_category[category])


def generate_timestamp(
    customer,
    start_timestamp,
    end_timestamp,
    rng,
):
    earliest_timestamp = max(
        customer["registration_date"],
        start_timestamp,
    )

    if earliest_timestamp > end_timestamp:
        raise ValueError(
            "Customer registration occurs after simulation end."
        )

    earliest_seconds = int(earliest_timestamp.timestamp())
    latest_seconds = int(end_timestamp.timestamp())

    timestamp = int(
        rng.integers(
            earliest_seconds,
            latest_seconds + 1,
        )
    )

    return datetime.fromtimestamp(
        timestamp,
        tz=timezone.utc,
    ).isoformat()



def get_session_id(identity, session_state, rng, counter):
    state = session_state.get(identity)

    if state is None or state["remaining"] <= 0:
        session_id = f"SES{counter:08d}"
        counter += 1

        session_state[identity] = {
            "session_id": session_id,
            "remaining": int(rng.integers(2, 9)),
        }

    state = session_state[identity]
    state["remaining"] -= 1

    return state["session_id"], counter



def generate_customer_events():
    rng = np.random.default_rng(RANDOM_SEED + 400)

    customers = load_customers()
    products_by_category = load_products()
    preferences = load_preferences()
    orders = load_orders()

    if len(orders) != EVENT_DISTRIBUTION["purchase"]:
        raise ValueError(
            "Purchase event count must match order count."
        )

    categories = list(CATEGORY_DISTRIBUTION.keys())

    base_probabilities = np.array([
        CATEGORY_DISTRIBUTION[category]
        for category in categories
    ], dtype=float)

    base_probabilities /= base_probabilities.sum()

    # Customer selection weights by segment.
    segment_weights = {
        "Frequent": 4.0,
        "Regular": 2.0,
        "Occasional": 1.0,
        "Inactive": 0.2,
    }

    customer_weights = np.array([
        segment_weights[customer["customer_segment"]]
        for customer in customers
    ], dtype=float)

    customer_weights /= customer_weights.sum()

    # Build exact event distribution.
    event_codes = np.concatenate([
        np.full(
            count,
            EVENT_CODES[event],
            dtype=np.int8,
        )
        for event, count in EVENT_DISTRIBUTION.items()
    ])

    total_events = sum(EVENT_DISTRIBUTION.values())

    if len(event_codes) != total_events:
        raise ValueError("Invalid event distribution.")

    if total_events % EVENT_BATCH_SIZE != 0:
        raise ValueError(
            "Total events must be divisible by batch size."
        )

    rng.shuffle(event_codes)

    # Exactly 10% of non-purchase events are anonymous.
    non_purchase_count = (
        total_events - EVENT_DISTRIBUTION["purchase"]
    )

    anonymous_count = round(
        non_purchase_count * ANONYMOUS_EVENT_RATE
    )

    anonymous_flags = np.concatenate([
        np.ones(anonymous_count, dtype=np.uint8),
        np.zeros(
            non_purchase_count - anonymous_count,
            dtype=np.uint8,
        ),
    ])

    rng.shuffle(anonymous_flags)

    anonymous_counter = 0
    purchase_counter = 0
    event_counter = 0
    session_counter = 1

    session_state = {}

    start_timestamp = datetime.fromisoformat(
        START_DATE
    ).replace(tzinfo=timezone.utc)

    end_timestamp = datetime.fromisoformat(
        END_DATE
    ).replace(
        hour=23,
        minute=59,
        second=59,
        tzinfo=timezone.utc,
    )

    output_dir = SYNTHETIC_DATA_DIR / "customer_events"
    output_dir.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "event_id",
        "customer_id",
        "anonymous_id",
        "product_id",
        "order_id",
        "event_type",
        "event_timestamp",
        "session_id",
        "event_metadata",
    ]

    for batch_index in range(
        total_events // EVENT_BATCH_SIZE
    ):
        output_file = output_dir / (
            f"customer_events_{batch_index + 1:03d}.csv"
        )

        batch_codes = event_codes[
            batch_index * EVENT_BATCH_SIZE:
            (batch_index + 1) * EVENT_BATCH_SIZE
        ]

        with output_file.open(
            "w", encoding="utf-8", newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames,
            )
            writer.writeheader()

            for code in batch_codes:
                event_type = CODE_TO_EVENT[int(code)]

                event_counter += 1

                # Purchase events are directly linked to orders.
                if event_type == "purchase":
                    order = orders[purchase_counter]
                    purchase_counter += 1

                    writer.writerow({
                        "event_id": f"EVT{event_counter:09d}",
                        "customer_id": order["customer_id"],
                        "anonymous_id": "",
                        "product_id": "",
                        "order_id": order["order_id"],
                        "event_type": "purchase",
                        "event_timestamp": order["order_date"],
                        "session_id": f"PUR{purchase_counter:08d}",
                        "event_metadata": json.dumps({
                            "source": "checkout",
                            "currency_code": order["currency_code"],
                            "order_status": order["order_status"],
                        }),
                    })

                    continue

                # Non-purchase event identity.
                is_anonymous = (
                    anonymous_flags[anonymous_counter] == 1
                )
                anonymous_counter += 1

                if is_anonymous:
                    customer = None
                    customer_id = ""
                    anonymous_id = (
                        f"ANON{int(rng.integers(1, 100_001)):06d}"
                    )
                    identity = anonymous_id

                else:
                    customer_index = int(
                        rng.choice(
                            len(customers),
                            p=customer_weights,
                        )
                    )

                    customer = customers[customer_index]
                    customer_id = customer["customer_id"]
                    anonymous_id = ""
                    identity = customer_id

                if customer is None:
                    timestamp_seconds = int(
                        rng.integers(
                            int(start_timestamp.timestamp()),
                            int(end_timestamp.timestamp()) + 1,
                        )
                    )

                    event_timestamp = datetime.fromtimestamp(
                        timestamp_seconds,
                        tz=timezone.utc,
                    ).isoformat()

                else:
                    event_timestamp = generate_timestamp(
                        customer,
                        start_timestamp,
                        end_timestamp,
                        rng,
                    )

                product_id = ""

                if event_type in PRODUCT_REQUIRED_EVENTS:
                    product_id = select_product(
                        customer_id,
                        categories,
                        products_by_category,
                        preferences,
                        base_probabilities,
                        rng,
                    )

                elif event_type == "product_search":
                    if rng.random() < 0.60:
                        product_id = select_product(
                            customer_id,
                            categories,
                            products_by_category,
                            preferences,
                            base_probabilities,
                            rng,
                        )

                session_id, session_counter = get_session_id(
                    identity,
                    session_state,
                    rng,
                    session_counter,
                )

                metadata = {
                    "source": "web",
                    "device_type": rng.choice([
                        "desktop",
                        "mobile",
                        "tablet",
                    ]),
                }

                if event_type == "product_search":
                    metadata["search_term"] = rng.choice([
                        "electronics",
                        "running shoes",
                        "home appliances",
                        "books",
                        "beauty products",
                        "wireless headphones",
                    ])

                writer.writerow({
                    "event_id": f"EVT{event_counter:09d}",
                    "customer_id": customer_id,
                    "anonymous_id": anonymous_id,
                    "product_id": product_id,
                    "order_id": "",
                    "event_type": event_type,
                    "event_timestamp": event_timestamp,
                    "session_id": session_id,
                    "event_metadata": json.dumps(metadata),
                })

        print(
            f"Batch {batch_index + 1:02d}/"
            f"{total_events // EVENT_BATCH_SIZE:02d} "
            f"generated: {EVENT_BATCH_SIZE:,}"
        )

    if purchase_counter != len(orders):
        raise ValueError("Not all orders received purchase events.")

    if anonymous_counter != non_purchase_count:
        raise ValueError("Invalid non-purchase event count.")

    print(f"Customer Events generated: {event_counter:,}")
    print(f"Purchase events: {purchase_counter:,}")
    print(f"Anonymous events: {anonymous_count:,}")
    print(f"Output: {output_dir}")


if __name__ == "__main__":
    generate_customer_events()
