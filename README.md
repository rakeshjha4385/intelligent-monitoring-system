# Intelligent Data Quality & Drift Monitoring System

Cloud-agnostic, modular, distributed-ready reference implementation for monitoring existing data platforms.

## What It Covers

- Existing data platform integration through connectors and orchestration hooks
- Metadata + lineage registry
- Data contract version store
- Profiling and baseline engine
- Schema and contract drift detection
- Anomaly detection with optional Isolation Forest and robust fallback
- Drift detection using PSI, KL divergence, JS divergence, and KS statistic
- Alert and incident routing
- Dashboard API
- Conversational AI explanation hook
- Remediation playbooks
- Feedback and retraining trigger hooks

## Quick Start

```bash
python3 -m monitoring_system.cli run-once \
  --contract contracts/customer_profile.yaml \
  --data data/customer_profile_current.csv \
  --baseline data/customer_profile_baseline.csv
```

Optional dashboard API:

```bash
python3 -m monitoring_system.api.app
```

Then open:

```text
http://127.0.0.1:8080/health
http://127.0.0.1:8080/runs/latest
```

## Architecture

```text
Existing Platform
  Sources -> Ingestion -> Processing -> Storage -> Feature/Model -> Consumption
       \          \            \           \             \              \
        ---------------- Monitoring Control Plane ----------------------

Monitoring Control Plane
  Metadata Registry
  Contract Store
  Profiling + Baseline Engine
  Schema/Contract Drift Detector
  Anomaly Detector
  Drift Detector
  Explainability Engine
  Alert Router
  Dashboard API
  Conversation AI Hook
  Remediation Engine
  Feedback/Retraining Loop
```

## Cloud Agnostic Design

All cloud/platform behavior sits behind interfaces:

- `connectors.base.DataConnector`
- `storage.base.ObjectStore`
- `registry.metadata_registry.MetadataRegistry`
- `observability.alerts.AlertSink`
- `remediation.engine.RemediationAction`

The included local filesystem implementation is for development and viva demonstration. Production adapters can be added for S3, ADLS, GCS, Snowflake, BigQuery, Kafka, Airflow, dbt, Databricks, Slack, Jira, PagerDuty, or ServiceNow.

