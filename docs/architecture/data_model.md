# RetailTech - Logical Data Model

## Entities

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

## Grain

| Entity | Grain |
|---|---|
| Customers | One row per customer |
| Products | One row per product |
| Orders | One row per order |
| Order Items | One row per order item |
| Customer Events | One row per event |

## Relationships

- Customers 1:N Orders
- Orders 1:N Order Items
- Products 1:N Order Items
- Customers 1:N Customer Events
- Products 1:N Customer Events