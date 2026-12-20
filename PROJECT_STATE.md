# PROJECT STATE

## 1. Project Information

- Project: ML Feature Store Platform
- Business: RetailTech
- Use Case: Personalized Product Recommendations
- Duration: 40 Development Days
- Current Day: 1
- Status: Day 1 Completed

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

- Customers
- Products
- Orders
- Order Items
- Customer Events

## 6. Initial Logical Data Model

### Customers
- customer_id (PK)
- name
- email
- registration_date
- country
- status

### Products
- product_id (PK)
- product_name
- category_id
- brand
- price
- status

### Orders
- order_id (PK)
- customer_id (FK)
- order_date
- order_status
- total_amount

### Order Items
- order_item_id (PK)
- order_id (FK)
- product_id (FK)
- quantity
- unit_price
- discount_amount

### Customer Events
- event_id (PK)
- customer_id (FK, nullable)
- anonymous_id (nullable)
- product_id (FK, nullable)
- event_type
- event_timestamp
- session_id
- event_metadata

## 7. Feature Store Design

### customer_features
Grain: One row per customer.

### customer_product_features
Grain: One row per customer-product combination.

### customer_category_features
Grain: One row per customer-category combination.

Feature definitions and initial calculation rules are documented in:

`docs/architecture/feature_specifications.md`

## 8. Repository Structure

- docs/architecture/
- docs/decisions/ADR/
- src/ingestion/
- src/transformations/
- src/feature_engineering/
- src/training/
- src/inference/
- src/monitoring/
- notebooks/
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

Initial repository setup completed.

Documentation Pull Requests merged into develop:
- Feature specifications.
- Initial architecture decisions.

## 10. Databricks Environment

### Unity Catalog

Catalog: `ml_retail`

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

### Development Environment

- Local virtual environment: `.venv`
- GitHub repository: `ml-feature-store-platform`
- Main branch: Created
- Develop branch: Created and published
- Unity Catalog: Validated
- Feature Engineering: Import successfully validated

## 11. Architecture Decision Records

- ADR-0001: Databricks as Main Data and ML Platform.
- ADR-0002: Medallion Architecture.
- ADR-0003: Feature Table Granularity.
- ADR-0004: Offline Feature Store First.

## 12. Progress

| Day | Status | Description |
|---|---|---|
| 1 | Completed | Business design, architecture, repository and environment setup |
| 2 | Pending | Data generation and ingestion foundation |
| 3-40 | Pending | Not started |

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

## 14. Pending Technical Decisions

- Exact Databricks Runtime version.
- Dependency version compatibility.
- Final interaction event weights.
- Temporal decay half-life validation.
- Order status and refund business rules.
- Anonymous customer identity resolution.
- Online Feature Store requirements.

## 15. Pending Tasks

- Generate synthetic RetailTech source datasets.
- Define source data contracts.
- Implement initial ingestion pipelines.
- Establish data quality checks.
- Create initial Bronze Delta tables.

## 16. Last Completed Task

Initial architecture and development environment setup.

Unity Catalog catalog and schemas successfully created.
Databricks Feature Engineering availability validated.

## 17. Next Action

Start Day 2:

Design and implement the synthetic RetailTech source data generation process, including customers, products, orders, order items and customer behavioral events.