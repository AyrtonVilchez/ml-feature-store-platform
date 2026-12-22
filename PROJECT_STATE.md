# PROJECT STATE

## 1. Project Information

- Project: ML Feature Store Platform
- Business: RetailTech
- Use Case: Personalized Product Recommendations
- Duration: 40 Development Days
- Current Day: 2
- Status: Day 2 Completed - Pending Git Commit

## 2. Business Requirements

- Personalized product recommendations.
- Customer purchasing behavior analysis.
- Product interaction analysis.
- Temporal preference analysis.
- Candidate Generation and Ranking Model.
- Historical and recent customer preferences.
- Discovery of new customer interests.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Platform | Databricks |
| Programming Language | Python |
| Distributed Processing | Apache Spark / PySpark |
| Storage | Delta Lake |
| Governance | Unity Catalog |
| Feature Store | Databricks Feature Engineering |
| Experiment Tracking | MLflow |
| Orchestration | Databricks Workflows |
| Version Control | Git / GitHub |
| Local Testing | Pytest |
| CI/CD | GitHub Actions |
| Deployment | Databricks Asset Bundles |
| Synthetic Data Generation | Python, Faker, NumPy |
| Local Data Validation | Pandas, Pytest |

## 4. Architecture Decisions

| Component | Decision |
|---|---|
| Cloud Platform | Databricks |
| Storage Format | Delta Lake |
| Architecture | Medallion |
| Catalog | ml_retail |
| Schemas | bronze, silver, gold, features, ml_ops |
| Initial Processing | Batch |
| Feature Store | Databricks Feature Engineering |
| Initial Feature Storage | Offline |
| Recommendation Strategy | Candidate Generation + Ranking |
| Feature Granularity | Customer, Customer-Product, Customer-Category |

## 5. Data Sources

The platform uses five primary source entities:

- Customers
- Products
- Orders
- Order Items
- Customer Events

### Source Dataset Configuration

| Entity | Expected Records | Actual Records |
|---|---:|---:|
| Customers | 50,000 | 50,000 |
| Products | 5,000 | 5,000 |
| Orders | 250,000 | 250,000 |
| Order Items | Approximately 750,000 | 750,289 |
| Customer Events | 3,000,000 | 3,000,000 |

Historical period:

- Start date: 2025-01-01
- End date: 2026-12-20
- Currency: USD
- Random seed: 42
- Timestamp convention: UTC

### Customers

- customer_id (PK)
- first_name
- last_name
- email
- registration_date
- country
- status
- customer_segment

Customer segment distribution:

| Segment | Share |
|---|---:|
| Frequent | 15% |
| Regular | 35% |
| Occasional | 30% |
| Inactive | 20% |

### Products

- product_id (PK)
- product_name
- category_id
- brand
- price
- status

Eight product categories are generated using the configured category distribution.

### Orders

- order_id (PK)
- customer_id (FK)
- order_date
- order_status
- total_amount
- currency_code

Order status distribution:

| Status | Share |
|---|---:|
| completed | 80% |
| shipped | 8% |
| processing | 5% |
| cancelled | 5% |
| returned | 2% |

### Order Items

- order_item_id (PK)
- order_id (FK)
- product_id (FK)
- quantity
- unit_price
- discount_amount

Business rules:

- Each order contains between 1 and 5 distinct product lines.
- Products cannot repeat within the same order.
- Quantity ranges from 1 to 3.
- Discounts are applied to a subset of order lines.
- Order totals are calculated from net order item amounts.

### Customer Events

- event_id (PK)
- customer_id (FK, nullable)
- anonymous_id (nullable)
- product_id (FK, nullable)
- order_id (FK, nullable)
- event_type
- event_timestamp
- session_id
- event_metadata

Event distribution:

| Event Type | Records |
|---|---:|
| product_view | 1,650,000 |
| product_search | 450,000 |
| add_to_cart | 360,000 |
| remove_from_cart | 150,000 |
| wishlist_add | 140,000 |
| purchase | 250,000 |
| Total | 3,000,000 |

Identity distribution:

- Identified events: 2,725,000.
- Anonymous events: 275,000.
- Anonymous events represent 10% of non-purchase events.

Purchase event semantics:

- A purchase event represents an order submission or checkout event.
- It does not necessarily represent a successfully completed transaction.
- Each order has exactly one corresponding purchase event.
- Purchase events match their corresponding order customer and timestamp.
- Orders with cancelled or returned statuses can also have purchase events.

## 6. Synthetic Data Generation

### Implementation

The following generation modules have been implemented:

- src/data_generation/config.py
- src/data_generation/generate_customers.py
- src/data_generation/generate_products.py
- src/data_generation/generate_customer_preferences.py
- src/data_generation/generate_orders.py
- src/data_generation/generate_order_items.py
- src/data_generation/generate_customer_events.py
- src/data_generation/validate_synthetic_data.py

### Generation Sequence

1. Customers.
2. Products.
3. Customer latent preference metadata.
4. Orders.
5. Order Items.
6. Customer Events.

### Behavioral Simulation

- Each customer receives between one and three latent preferred categories.
- Product selection uses an initial 85% preference influence and 15% exploration influence.
- Customer activity varies according to behavioral segment.
- Customer preferences are stored separately as generation metadata.
- Latent preferences are not automatically exposed as source customer attributes or model features.

### Customer Events Batch Processing

| Parameter | Value |
|---|---:|
| Total records | 3,000,000 |
| Batch size | 250,000 |
| Number of batches | 12 |

Output files:

customer_events_001.csv through customer_events_012.csv.

### Output Structure

```text
data/
└── synthetic/
    ├── _metadata/
    │   └── customer_preferences.csv
    ├── customers/
    │   └── customers.csv
    ├── products/
    │   └── products.csv
    ├── orders/
    │   └── orders.csv
    ├── order_items/
    │   └── order_items.csv
    └── customer_events/
        ├── customer_events_001.csv
        ├── ...
        └── customer_events_012.csv
```

Generated CSV files are excluded from Git version control.

Generator scripts, configuration, documentation, and tests are maintained in Git.

## 7. Feature Store Design

### customer_features

Grain: One row per customer.

### customer_product_features

Grain: One row per customer-product combination.

### customer_category_features

Grain: One row per customer-category combination.

Feature definitions and initial calculation rules are documented in:

docs/architecture/feature_specifications.md

## 8. Repository Structure

- docs/architecture/
- docs/decisions/ADR/
- docs/data/
- src/data_generation/
- src/ingestion/
- src/transformations/
- src/feature_engineering/
- src/training/
- src/inference/
- src/monitoring/
- notebooks/
- tests/data_generation/
- tests/unit/
- tests/integration/
- tests/data_quality/
- resources/
- .github/workflows/

## 9. Git Strategy

- main: Stable project version.
- develop: Integration branch.
- feature/*: Feature development.
- bugfix/*: Bug fixes.
- docs/*: Documentation changes.

The develop branch is the current integration branch.

Day 1 repository setup and architecture documentation were completed.

Day 2 implementation files are currently prepared locally and pending commit and push to develop.

## 10. Databricks Environment

### Unity Catalog

Catalog: ml_retail

Schemas:

- bronze
- silver
- gold
- features
- ml_ops

Additional system schemas visible:

- default
- information_schema

Catalog and schemas successfully created.

### Runtime Environment

| Component | Reported Version |
|---|---|
| Python | 3.12.3 |
| PySpark | 4.3.0.dev0 |
| Apache Spark | 4.2.0 |
| Databricks Feature Engineering | Available |

Databricks Runtime version: Pending explicit confirmation.

### Local Development Environment

| Component | Version / Configuration |
|---|---|
| Python | 3.13.7 |
| Pytest | 9.2.0 |
| Faker | 40.83.0 |
| pytest-cov | 7.1.0 |
| Virtual Environment | .venv |

Local Git repository:

ml-feature-store-platform

GitHub integration:

- main branch: Created.
- develop branch: Created and published.

## 11. Architecture Decision Records

- ADR-0001: Databricks as Main Data and ML Platform.
- ADR-0002: Medallion Architecture.
- ADR-0003: Feature Table Granularity.
- ADR-0004: Offline Feature Store First.

## 12. Progress

| Day | Status | Description |
|---|---|---|
| 1 | Completed | Business design, architecture, repository and environment setup |
| 2 | Completed - Pending Commit | Synthetic data design, generation and integrity validation |
| 3-40 | Pending | Not started |

### Day 2 Validation Results

All five source datasets were generated successfully.

Validated:

- 50,000 unique customers.
- 5,000 unique products.
- 250,000 orders.
- 750,289 order items.
- 3,000,000 customer events.
- 275,000 anonymous events.
- 250,000 purchase events.
- 3,000,000 unique event IDs.
- Valid tested foreign key relationships.
- Between one and five distinct product lines per order.
- Exactly one purchase event per order.
- Purchase event customer and timestamp consistency.

### Automated Tests

Pytest execution:

- Total tests: 6.
- Passed: 6.
- Failed: 0.
- Execution time: 20.54 seconds.

Test coverage includes:

- Customer record count and unique identifiers.
- Customer segment distribution.
- Product record count and unique identifiers.
- Product category distribution.
- Positive product prices.
- Synthetic data referential integrity and business rules.

## 13. Completed Decisions

- Recommendation system with Candidate Generation and Ranking.
- Historical and recent customer preferences.
- Customer-product interaction scoring.
- Temporal decay of interaction signals.
- Separate feature tables by entity grain.
- Medallion architecture.
- Databricks as the primary platform.
- Offline Feature Store as the initial implementation.
- Explicit temporal reference for feature calculations.
- Independent Unity Catalog catalog for this project.
- Synthetic source data generated with reproducible configuration.
- Customer Events generated in 12 batches.
- Purchase events represent order submission rather than confirmed order completion.

## 14. Pending Technical Decisions

- Exact Databricks Runtime version.
- Dependency version compatibility.
- Final interaction event weights.
- Temporal decay half-life validation.
- Order status and refund business rules.
- Anonymous customer identity resolution.
- Online Feature Store requirements.
- Validation of advanced temporal and behavioral simulation assumptions.

## 15. Pending Tasks

- Commit and push Day 2 implementation to develop.
- Define formal source data contracts.
- Implement initial ingestion pipelines.
- Establish Bronze data quality checks.
- Create initial Bronze Delta tables.

## 16. Last Completed Task

Synthetic RetailTech source dataset generation and validation.

All five source entities were successfully generated.

Referential integrity and business-rule validations passed.

All six automated Pytest tests passed.

Synthetic data design documentation updated.

## 17. Next Action

Complete the Day 2 Git commit and push to develop.

After confirming the repository is synchronized, start Day 3 according to the project roadmap.