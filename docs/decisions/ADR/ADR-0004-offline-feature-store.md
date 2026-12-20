# ADR-0004: Offline Feature Store First

## Status
Accepted

## Date
2026-12-20

## Context

The recommendation platform requires feature generation
for model training, experimentation and batch inference.

The project must also preserve historical feature values
and prevent future information from being used during
model training.

Online feature serving may become necessary when the
recommendation platform requires low-latency predictions.

## Decision

The initial implementation will prioritize an offline
Feature Store using Databricks Feature Engineering and
Delta Lake.

The feature architecture must support:

- Historical feature generation.
- Reproducible feature calculations.
- Feature versioning and traceability.
- Point-in-time correct feature retrieval.
- Batch model training and inference.

All time-dependent feature calculations must use an
explicit reference timestamp (`as_of_timestamp`).

Feature values used for a historical prediction must
only depend on information available at or before the
corresponding reference timestamp.

## Alternatives Considered

1. Offline and online Feature Store from the beginning.
2. Offline Feature Store first, online serving later.
3. Direct feature calculations inside model training pipelines.

## Consequences

### Positive

- Simpler initial architecture.
- Strong support for historical analysis and training.
- Consistent feature definitions across workloads.
- Reduced risk of temporal data leakage.
- Clear path toward future online serving.

### Negative

- Offline storage alone does not provide low-latency
  online feature retrieval.
- Online serving will require additional architecture
  and synchronization decisions.

## Notes

Online Feature Store capabilities will be evaluated in a
later development stage based on serving requirements.

Point-in-time correctness must be validated during
feature engineering and model dataset construction.