
import pytest

from src.data_generation.config import SYNTHETIC_DATA_DIR
from src.data_generation.validate_synthetic_data import validate


def synthetic_data_available():
    required_files = [
        SYNTHETIC_DATA_DIR / "customers" / "customers.csv",
        SYNTHETIC_DATA_DIR / "products" / "products.csv",
        SYNTHETIC_DATA_DIR / "orders" / "orders.csv",
        SYNTHETIC_DATA_DIR / "order_items" / "order_items.csv",
    ]

    events_dir = SYNTHETIC_DATA_DIR / "customer_events"
    event_files = list(events_dir.glob("customer_events_*.csv"))

    return all(path.exists() for path in required_files) and len(event_files) == 12


@pytest.mark.skipif(
    not synthetic_data_available(),
    reason="Synthetic datasets are not available. Generate them before running integration tests.",
)
def test_synthetic_data_integrity():
    """
    Validate referential integrity and business rules
    across all synthetic source datasets.
    """
    validate()
