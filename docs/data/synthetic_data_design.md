# Synthetic Data Design — RetailTech

## 1. Purpose

This document defines the technical design and business rules for generating synthetic data for the RetailTech recommendation platform.

The dataset simulates an e-commerce environment with customers, products, orders, order items, and customer interactions.

The generated data will be used to develop and evaluate data engineering pipelines, feature engineering processes, and personalized recommendation models.

## 2. Dataset Configuration

| Parameter | Value |
|---|---:|
| Customers | 50,000 |
| Products | 5,000 |
| Orders | 250,000 |
| Order Items | 250,000–1,250,000 (expected average: 750,000) |
| Customer Events | 3,000,000 |
| Historical start date | 2025-01-01 |
| Historical end date | 2026-12-20 |
| Currency | USD |
| Random seed | 42 |
| Anonymous events | 10% of non-purchase events |
| Customer Events batch size | 250,000 |
| Customer Events batches | 12 |

All generated records must fall within the configured historical period.

## 3. Source Entities

### 3.1 Customers

Grain: one record per customer.

| Field | Type | Description |
|---|---|---|
| customer_id | STRING | Unique customer identifier |
| first_name | STRING | Customer first name |
| last_name | STRING | Customer last name |
| email | STRING | Unique email address |
| registration_date | DATE | Customer registration date |
| country | STRING | Customer country |
| status | STRING | Customer status |
| customer_segment | STRING | Synthetic behavioral segment |

Customer segments:

| Segment | Share |
|---|---:|
| Frequent | 15% |
| Regular | 35% |
| Occasional | 30% |
| Inactive | 20% |

Segments control simulated activity. They are generation metadata and must not automatically be used as model input features.

### 3.2 Products

Grain: one record per product.

| Field | Type | Description |
|---|---|---|
| product_id | STRING | Unique product identifier |
| product_name | STRING | Product name |
| category_id | STRING | Product category |
| brand | STRING | Product brand |
| price | DECIMAL(12,2) | Product price in USD |
| status | STRING | Product availability status |

Product categories:

| Category | Share |
|---|---:|
| Electronics | 20% |
| Fashion | 20% |
| Home & Kitchen | 15% |
| Sports & Outdoors | 12% |
| Beauty & Personal Care | 10% |
| Books | 8% |
| Toys & Games | 8% |
| Automotive | 7% |

Prices must be generated using category-specific distributions.

### 3.3 Orders

Grain: one record per order.

| Field | Type | Description |
|---|---|---|
| order_id | STRING | Unique order identifier |
| customer_id | STRING | Customer foreign key |
| order_date | TIMESTAMP | Order creation timestamp |
| order_status | STRING | Order status |
| total_amount | DECIMAL(12,2) | Net order amount in USD |
| currency_code | STRING | Transaction currency |

Order status distribution:

| Status | Share |
|---|---:|
| completed | 80% |
| shipped | 8% |
| processing | 5% |
| cancelled | 5% |
| returned | 2% |

Every order must reference an existing customer.

Cancelled orders must not contribute to completed-purchase features. Returned orders must be distinguishable from completed orders for subsequent business-rule handling.

### 3.4 Order Items

Grain: one record per item within an order.

| Field | Type | Description |
|---|---|---|
| order_item_id | STRING | Unique order item identifier |
| order_id | STRING | Order foreign key |
| product_id | STRING | Product foreign key |
| quantity | INTEGER | Units purchased |
| unit_price | DECIMAL(12,2) | Price per unit in USD |
| discount_amount | DECIMAL(12,2) | Total discount for the line |

Each order must contain between 1 and 5 distinct product lines.

Every order item must reference an existing order and product.

Line net amount:

`quantity * unit_price - discount_amount`

Order total:

`SUM(line net amount)`

The generated order total must match the sum of its order item amounts.

### 3.5 Customer Events

Grain: one record per customer interaction event.

| Field | Type | Description |
|---|---|---|
| event_id | STRING | Unique event identifier |
| customer_id | STRING | Customer identifier; nullable |
| anonymous_id | STRING | Anonymous visitor identifier; nullable |
| product_id | STRING | Product identifier; nullable |
| order_id | STRING | Related order identifier; nullable |
| event_type | STRING | Interaction type |
| event_timestamp | TIMESTAMP | Event timestamp |
| session_id | STRING | Session identifier |
| event_metadata | STRING | JSON-formatted event metadata |

Event distribution:

| Event type | Records | Share |
