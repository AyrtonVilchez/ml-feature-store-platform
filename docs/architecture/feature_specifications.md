# Feature Specifications

## 1. Purpose

This document defines the initial feature specifications for the RetailTech personalized product recommendation platform.

It establishes the business meaning, entity grain, calculation logic, data types, source tables, temporal windows, and data handling rules for each feature.

The features will support a two-stage recommendation system:

1. **Candidate Generation:** Identify relevant products for each customer based on historical preferences, recent interactions, and product relevance.
2. **Ranking Model:** Rank candidate products according to customer preferences, behavioral signals, product characteristics, and temporal relevance.

The feature definitions in this document are initial design proposals and may evolve during implementation.

---

## 2. Feature Engineering Principles

The feature engineering process will follow these principles:

### 2.1 Historical and Recent Preferences

Customer preferences will combine two complementary perspectives:

- **Historical preferences:** Capture long-term customer interests, purchasing habits, and category affinity.
- **Recent preferences:** Capture changes in customer behavior and emerging interests through recent purchases and digital interactions.

Historical behavior provides stability, while recent behavior allows recommendations to adapt to changing customer needs.

### 2.2 Temporal Relevance

Customer behavior changes over time. Therefore, features will consider different temporal windows:

| Window | Purpose |
|---|---|
| 7 days | Very recent behavior and emerging interests |
| 30 days | Short-term preferences |
| 90 days | Medium-term preferences |
| All time | Long-term purchasing behavior |

Not every feature will require all temporal windows. The appropriate window will depend on its business meaning.

### 2.3 Data Leakage Prevention

All time-dependent features must be calculated using an explicit reference timestamp (`as_of_timestamp`).

Only information available at or before that timestamp can contribute to a feature value.

This ensures reproducible feature generation and prevents future information from leaking into model training.

### 2.4 Feature Granularity

Features will be separated according to their entity grain.

A feature table must not combine entities with different granularities unless there is an explicit aggregation or modeling reason.

### 2.5 Reproducibility

Feature calculations must be deterministic for a given input dataset, reference timestamp, and feature definition version.

---

## 3. Feature Store Design

The initial design includes three primary feature tables.

| Feature Table | Entity Grain | Primary Key |
|---|---|---|
| customer_features | One row per customer | customer_id |
| customer_product_features | One row per customer-product combination | customer_id, product_id |
| customer_category_features | One row per customer-category combination | customer_id, category_id |

These tables will initially support offline feature storage.

The online feature serving architecture will be evaluated in a later development stage.

---

## 4. Customer Features

### 4.1 Table Definition

**Table:** `customer_features`

**Grain:** One row per customer.

**Primary Key:** `customer_id`

**Source Tables:**
- silver.customers
- silver.orders
- silver.order_items

### 4.2 Initial Features

| Feature Name | Data Type | Description |
|---|---|---|
| total_orders | BIGINT | Total number of valid customer orders |
| total_products_purchased | BIGINT | Total quantity of products purchased |
| distinct_products_purchased | BIGINT | Number of distinct products purchased |
| days_since_last_purchase | INT | Days elapsed since the customer's last valid purchase |
| customer_lifetime_value | DECIMAL(18,2) | Total monetary value of valid customer purchases |
| orders_30d | BIGINT | Number of valid orders in the last 30 days |
| orders_90d | BIGINT | Number of valid orders in the last 90 days |
| avg_order_value | DECIMAL(18,2) | Average monetary value per valid order |

### 4.3 Calculation Logic

**total_orders**

Count distinct valid orders associated with the customer.

**total_products_purchased**

Sum the purchased quantity across valid order items.

**distinct_products_purchased**

Count distinct products purchased by the customer.

**days_since_last_purchase**

Calculate the number of days between `as_of_timestamp` and the customer's most recent valid purchase date.

**customer_lifetime_value**

Sum the net monetary value of valid purchases, considering discounts and the agreed treatment of refunds.

**orders_30d / orders_90d**

Count valid orders whose purchase timestamps fall within the corresponding lookback window.

**avg_order_value**

Calculate the average net monetary value of valid orders.

### 4.4 Business Rules

- Cancelled and rejected orders must not contribute to purchase features.
- Only valid order items will contribute to product quantity and monetary calculations.
- Refunds and returns must follow an explicit business rule before contributing to monetary features.
- Customers without purchase history must remain eligible for feature generation when they exist in the customer source.
- Missing purchase history must not automatically be interpreted as a data error.

---

## 5. Customer-Product Features

### 5.1 Table Definition

**Table:** `customer_product_features`

**Grain:** One row per customer-product combination.

**Primary Key:** `(customer_id, product_id)`

**Source Tables:**
- silver.orders
- silver.order_items
- silver.customer_events
- silver.products

### 5.2 Initial Features

| Feature Name | Data Type | Description |
|---|---|---|
| customer_product_purchase_count | BIGINT | Number of valid purchases of a product by a customer |
| customer_product_quantity | BIGINT | Total units of a product purchased by a customer |
| product_views_7d | BIGINT | Product views during the last 7 days |
| product_views_30d | BIGINT | Product views during the last 30 days |
| product_add_to_cart_30d | BIGINT | Add-to-cart interactions during the last 30 days |
| product_purchases_90d | BIGINT | Product purchases during the last 90 days |
| days_since_last_product_view | INT | Days since the last product view |
| days_since_last_product_purchase | INT | Days since the last valid product purchase |
| customer_product_interaction_score | DOUBLE | Time-weighted interaction score for the customer-product pair |

### 5.3 Interaction Events

The platform will initially consider these behavioral events:

| Event | Business Meaning |
|---|---|
| product_view | Customer viewed a product |
| product_search | Customer searched for a product |
| add_to_cart | Customer added a product to the cart |
| remove_from_cart | Customer removed a product from the cart |
| wishlist_add | Customer added a product to a wishlist |
| purchase | Customer completed a purchase |

### 5.4 Initial Interaction Weights

The following values are illustrative initial weights, not final business decisions.

| Event | Initial Weight |
|---|---:|
| product_view | +1 |
| product_search | +2 |
| wishlist_add | +3 |
| add_to_cart | +5 |
| purchase | +8 |
| remove_from_cart | -3 |

The interaction scoring mechanism will consider:

- Event type.
- Event timestamp.
- Interaction recency.
- Event duplication.
- Customer identity resolution.
- Whether an event is already represented by a transactional purchase.

### 5.5 Temporal Decay

Recent interactions should have more influence than older interactions.

An initial exponential decay approach is proposed:

`score = SUM(weight_i * 2^(-age_days_i / half_life_days))`

Where:

- `weight_i`: Initial weight assigned to the event.
- `age_days_i`: Age of the interaction relative to `as_of_timestamp`.
- `half_life_days`: Time required for an interaction's contribution to decrease by 50%.

An initial half-life of 7 days will be evaluated.

The weights and half-life are configurable parameters and will be validated experimentally.

### 5.6 Business Rules

- Duplicate events must be detected and handled.
- Anonymous interactions may be associated with registered customers when identity resolution is available and reliable.
- Anonymous events without a resolved customer identity must not be assigned arbitrarily to a customer.
- Transactional purchases and purchase events must not be counted twice.
- Negative interactions must be considered without automatically interpreting them as permanent product rejection.
- Product availability and status must be considered during recommendation generation.

---

## 6. Customer-Category Features

### 6.1 Table Definition

**Table:** `customer_category_features`

**Grain:** One row per customer-category combination.

**Primary Key:** `(customer_id, category_id)`

**Source Tables:**
- silver.orders
- silver.order_items
- silver.products
- silver.customer_events

### 6.2 Initial Features

| Feature Name | Data Type | Description |
|---|---|---|
| customer_category_purchase_count | BIGINT | Number of purchased items within a category |
| customer_category_purchase_ratio | DOUBLE | Category purchase quantity divided by total customer purchase quantity |
| category_purchase_count_30d | BIGINT | Purchased quantity within the category during the last 30 days |
| category_purchase_count_90d | BIGINT | Purchased quantity within the category during the last 90 days |
| category_purchase_count_all_time | BIGINT | Historical purchased quantity within the category |
| category_last_purchase_date | DATE | Most recent valid purchase date within the category |
| category_purchase_ratio_30d | DOUBLE | Category purchase quantity divided by total customer purchase quantity during the last 30 days |

### 6.3 Business Rules

- Category preferences must account for both historical and recent purchasing behavior.
- Recent category activity should help identify changes in customer interests.
- Historical category activity should provide a stable representation of customer preferences.
- Category ratios must handle zero denominators safely.
- Customers may have multiple category preferences.
- Category recommendations should prioritize relevant historically preferred categories while allowing discovery of new categories.

---

## 7. Temporal Feature Calculation

All temporal features must use an explicit `as_of_timestamp`.

The initial lookback windows are:

| Window | Definition |
|---|---|
| 7 days | Events and transactions within the 7 days preceding the reference timestamp |
| 30 days | Events and transactions within the 30 days preceding the reference timestamp |
| 90 days | Events and transactions within the 90 days preceding the reference timestamp |
| All time | All eligible historical records available at the reference timestamp |

The temporal boundary convention will be standardized during implementation.

Feature calculations must never include records occurring after the reference timestamp.

---

## 8. Data Quality and Null Handling

Initial data quality requirements:

- Primary keys must not be null.
- Customer-product and customer-category keys must be valid.
- Quantities must be positive for valid purchase records.
- Monetary values must follow agreed currency and precision rules.
- Event timestamps must be valid.
- Duplicate transactional records and events must be identified.
- Invalid or unresolved records must be handled according to the data quality and quarantine strategy.

Null handling:

- Customers without purchase history may have zero-valued aggregate purchase features.
- Missing timestamps must not be replaced with arbitrary dates.
- Ratios with zero denominators must have an explicitly defined result.
- Missing customer or product identities must not be silently assigned.

---

## 9. Feature Engineering Roadmap

Feature development will follow these stages:

1. Build customer-level historical and recent purchasing features.
2. Build customer-product interaction and purchasing features.
3. Build customer-category preference features.
4. Integrate temporal decay and behavioral interaction signals.
5. Validate feature consistency and data quality.
6. Register the resulting feature tables in Databricks Feature Engineering.
7. Integrate features into Candidate Generation and Ranking Model pipelines.

---

## 10. Open Design Decisions

The following decisions remain pending validation:

- Final list of valid order statuses.
- Treatment of refunds and returned products.
- Currency normalization and monetary calculations.
- Final interaction event weights.
- Temporal decay half-life.
- Anonymous-to-registered customer identity resolution.
- Exact temporal window boundary convention.
- Feature table refresh strategy.
- Offline and online feature serving requirements.
- Feature versioning and point-in-time lookup strategy.

These decisions must be documented and validated before production implementation.

---

## 11. Version History

| Version | Description |
|---|---|
| 0.1 | Initial feature specifications and design principles |
