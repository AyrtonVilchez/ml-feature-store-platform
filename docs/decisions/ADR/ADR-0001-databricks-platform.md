# ADR-0001: Databricks as the Main Data and ML Platform

## Status
Accepted

## Date
2026-12-20

## Context

RetailTech requires an integrated platform to support an end-to-end
Data Engineering and Machine Learning solution.

The platform must support:

- Batch and incremental data ingestion.
- Distributed data processing.
- Lakehouse storage.
- Data quality and transformations.
- Feature engineering and Feature Store.
- Machine Learning model training and tracking.
- Model inference and monitoring.
- Workflow orchestration.

The solution must also support scalable development and integration
between Data Engineering and Machine Learning components.

## Decision

Databricks will be the primary platform for the project.

The initial technology stack will include:

- Apache Spark / PySpark.
- Delta Lake.
- Unity Catalog.
- Databricks Feature Engineering.
- MLflow.
- Databricks Workflows.
- Databricks Asset Bundles.

Python and Pytest will support local development and testing.
GitHub will manage source code and version control.

## Alternatives Considered

1. Self-managed Apache Spark environment.
2. Cloud-native services from multiple providers.
3. Databricks Lakehouse Platform.

## Consequences

### Positive

- Integrated Data Engineering and Machine Learning capabilities.
- Native integration between Delta Lake, Unity Catalog and MLflow.
- Support for scalable distributed processing.
- Centralized governance and data discovery.

### Negative

- Platform-specific implementation dependencies.
- Some capabilities depend on workspace configuration and
  available Databricks features.
- Local development and Databricks execution environments
  may require dependency compatibility management.

## Notes

The exact Databricks Runtime and dependency versions will be
defined during environment configuration.