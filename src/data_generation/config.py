
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SYNTHETIC_DATA_DIR = PROJECT_ROOT / "data" / "synthetic"

# Reproducibility
RANDOM_SEED = 42

# Historical period
START_DATE = "2025-01-01"
END_DATE = "2026-12-20"

# Dataset sizes
CUSTOMERS_COUNT = 50_000
PRODUCTS_COUNT = 5_000
ORDERS_COUNT = 250_000
CUSTOMER_EVENTS_COUNT = 3_000_000

# Transaction configuration
CURRENCY_CODE = "USD"
MIN_ITEMS_PER_ORDER = 1
MAX_ITEMS_PER_ORDER = 5

# Customer segments
CUSTOMER_SEGMENT_DISTRIBUTION = {
    "Frequent": 0.15,
    "Regular": 0.35,
    "Occasional": 0.30,
    "Inactive": 0.20,
}

# Product categories
CATEGORY_DISTRIBUTION = {
    "Electronics": 0.20,
    "Fashion": 0.20,
    "Home & Kitchen": 0.15,
    "Sports & Outdoors": 0.12,
    "Beauty & Personal Care": 0.10,
    "Books": 0.08,
    "Toys & Games": 0.08,
    "Automotive": 0.07,
}

# Product status
PRODUCT_STATUS_DISTRIBUTION = {
    "active": 0.92,
    "discontinued": 0.08,
}

# Customer status
CUSTOMER_STATUS_DISTRIBUTION = {
    "active": 0.90,
    "inactive": 0.10,
}

# Output directories
CUSTOMERS_OUTPUT_DIR = SYNTHETIC_DATA_DIR / "customers"
PRODUCTS_OUTPUT_DIR = SYNTHETIC_DATA_DIR / "products"

# Customer Events
EVENT_BATCH_SIZE = 250_000

EVENT_DISTRIBUTION = {
    "product_view": 1_650_000,
    "product_search": 450_000,
    "add_to_cart": 360_000,
    "remove_from_cart": 150_000,
    "wishlist_add": 140_000,
    "purchase": 250_000,
}

ANONYMOUS_EVENT_RATE = 0.10

PREFERENCE_INFLUENCE = 0.85
EXPLORATION_INFLUENCE = 0.15