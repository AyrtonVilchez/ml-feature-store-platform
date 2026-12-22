# ADR-0003: Feature Table Granularity

## Status
Accepted

## Date
2026-12-20

## Context

The recommendation platform requires features representing
different levels of customer behavior.

Examples include:

- Overall customer purchasing behavior.
- Customer interaction with individual products.
- Customer preferences across product categories.

Combining these features into a single table could introduce
incorrect aggregations, duplicated records and ambiguous
feature semantics.

## Decision

Feature tables will be separated according to their
entity grain.

The initial design includes:

### customer_features

Grain:
One row per customer.

Primary key:
customer_id

Purpose:
Represent general customer behavior and purchasing history.

### customer_product_features

Grain:
One row per customer-product combination.

Primary key:
customer_id, product_id

Purpose:
Represent customer preferences and interactions with
individual products.

### customer_category_features

Grain:
One row per customer-category combination.

Primary key:
customer_id, category_id

Purpose:
Represent customer preferences and purchasing behavior
across product categories.

## Alternatives Considered

1. One consolidated feature table.
2. Separate feature tables by entity grain.
3. A fully denormalized feature table.

## Consequences

### Positive

- Explicit feature granularity.
- Reduced risk of incorrect joins and aggregations.
- Better feature reuse.
- Clearer feature ownership.
- Easier integration with different recommendation stages.

### Negative

- Additional feature tables to maintain.
- More complex feature retrieval when multiple grains
  are required.
- Joins must preserve entity relationships and expected grain.

## Notes

Candidate Generation and Ranking Model pipelines may
consume features from multiple tables.

Feature joins must preserve the intended prediction grain
and avoid data leakage.