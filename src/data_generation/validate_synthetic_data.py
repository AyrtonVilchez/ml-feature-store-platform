
from pathlib import Path

import pandas as pd

from src.data_generation.config import SYNTHETIC_DATA_DIR


def load_csv(directory: str, filename: str) -> pd.DataFrame:
    path = SYNTHETIC_DATA_DIR / directory / filename
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return pd.read_csv(path, dtype=str)


def validate():
    customers = load_csv("customers", "customers.csv")
    products = load_csv("products", "products.csv")
    orders = load_csv("orders", "orders.csv")
    order_items = load_csv("order_items", "order_items.csv")

    event_files = sorted(
        (SYNTHETIC_DATA_DIR / "customer_events").glob(
            "customer_events_*.csv"
        )
    )
    events = pd.concat(
        [pd.read_csv(file, dtype=str) for file in event_files],
        ignore_index=True,
    )

    customer_ids = set(customers["customer_id"])
    product_ids = set(products["product_id"])
    order_ids = set(orders["order_id"])

    # 1. Primary keys
    assert customers["customer_id"].is_unique
    assert products["product_id"].is_unique
    assert orders["order_id"].is_unique
    assert order_items["order_item_id"].is_unique
    assert events["event_id"].is_unique

    # 2. Foreign keys
    assert set(orders["customer_id"]).issubset(customer_ids)
    assert set(order_items["order_id"]).issubset(order_ids)
    assert set(order_items["product_id"]).issubset(product_ids)

    identified_events = events["customer_id"].dropna()
    event_products = events["product_id"].dropna()
    purchase_events = events[events["event_type"] == "purchase"]

    assert set(identified_events).issubset(customer_ids)
    assert set(event_products).issubset(product_ids)
    assert set(purchase_events["order_id"]).issubset(order_ids)

    # 3. Anonymous and identified events
    anonymous_mask = events["anonymous_id"].notna()
    identified_mask = events["customer_id"].notna()

    assert (anonymous_mask & identified_mask).sum() == 0
    assert (anonymous_mask | identified_mask).all()

    # 4. Every order must have between 1 and 5 items
    items_per_order = order_items.groupby("order_id").size()

    assert set(items_per_order.index) == order_ids
    assert items_per_order.between(1, 5).all()

    # No repeated product in the same order
    assert not order_items.duplicated(
        subset=["order_id", "product_id"]
    ).any()

    # 5. One purchase event per order
    assert len(purchase_events) == len(orders)
    assert purchase_events["order_id"].is_unique

    # 6. Purchase event must match its order
    purchase_check = purchase_events[
        ["order_id", "customer_id", "event_timestamp"]
    ].merge(
        orders[["order_id", "customer_id", "order_date"]],
        on="order_id",
        how="inner",
        suffixes=("_event", "_order"),
        validate="one_to_one",
    )

    assert (
        purchase_check["customer_id_event"]
        == purchase_check["customer_id_order"]
    ).all()

    event_dates = pd.to_datetime(
        purchase_check["event_timestamp"], utc=True
    )
    order_dates = pd.to_datetime(
        purchase_check["order_date"], utc=True
    )

    assert (event_dates == order_dates).all()

    print("\nALL DATA INTEGRITY VALIDATIONS PASSED")
    print(f"Customers: {len(customers):,}")
    print(f"Products: {len(products):,}")
    print(f"Orders: {len(orders):,}")
    print(f"Order Items: {len(order_items):,}")
    print(f"Customer Events: {len(events):,}")
    print(f"Purchase events validated: {len(purchase_events):,}")


if __name__ == "__main__":
    validate()
