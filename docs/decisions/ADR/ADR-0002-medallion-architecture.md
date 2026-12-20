# ADR-0002: Medallion Architecture

## Status
Accepted

## Date
2026-12-20

## Context

RetailTech receives data from multiple business sources,
including customers, products, orders, order items and
customer behavioral events.

The platform needs a structured architecture to preserve
source information, progressively improve data quality and
prepare trusted datasets for analytical and ML workloads.

## Decision

The project will implement a Medallion Architecture
using Delta Lake.

The architecture will contain three primary layers:

### Bronze

Purpose:
Preserve ingested source data with its original business
content and ingestion metadata.

Responsibilities:
- Source data ingestion.
- Schema and ingestion metadata management.
- Traceability.
- Duplicate detection and ingestion controls.
- Support for reprocessing.

### Silver

Purpose:
Produce validated, standardized and conformed datasets.

Responsibilities:
- Data type standardization.
- Data cleansing.
- Deduplication.
- Business rule validation.
- Referential integrity checks.
- Entity resolution where applicable.
- Data quality quarantine.

### Gold

Purpose:
Provide business-oriented and analytical datasets.

Responsibilities:
- Customer and product analytical datasets.
- Purchase behavior aggregations.
- Customer preference analysis.
- Reusable datasets for feature engineering.

## Data Organization

The initial Unity Catalog structure will be:

Catalog: ml_retail

Schemas:
- bronze
- silver
- gold
- features
- ml_ops

## Alternatives Considered

1. Single-layer data architecture.
2. Two-layer architecture.
3. Medallion Architecture.

## Consequences

### Positive

- Clear separation of responsibilities.
- Improved data lineage and traceability.
- Reusable and standardized datasets.
- Easier data quality management.
- Support for incremental processing and reprocessing.

### Negative

- Additional storage and processing requirements.
- More pipeline components to maintain.
- Data movement between layers must be managed carefully.

## Notes

Batch processing will be implemented initially.
Incremental processing and streaming capabilities will
be introduced as the project evolves.

The proposed catalog and schema configuration must be
validated against the Databricks workspace.