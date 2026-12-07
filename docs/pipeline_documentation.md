# Pipeline Documentation

## 1. Overview

The Serverless Data Quality Monitoring pipeline processes financial transaction datasets through a series of ingestion, validation, transformation, auditing and reporting stages.

The implementation uses Python, pandas and DuckDB, with modular components for data processing, incremental loading and monitoring.

The current pipeline runs locally. AWS services are documented as the proposed deployment architecture.

## 2. Pipeline Objectives

- Ingest initial and incremental transaction files.
- Validate incoming records using configurable quality rules.
- Normalise supported inconsistent values.
- Identify duplicate and invalid records.
- Separate valid and rejected records.
- Maintain transaction-level audit information.
- Generate quality reports and execution metrics.

## 3. End-to-End Pipeline Architecture

```mermaid id="w0j4dx"
flowchart TD
    A["Transaction CSV Files"] --> B["File Ingestion"]
    B --> C["Batch Management"]
    C --> D["Pipeline Orchestrator"]

    D --> E["Data Preparation"]
    E --> F["Data Normalisation"]
    F --> G["Quality Validation"]

    G --> H["Null Checks"]
    G --> I["Duplicate Checks"]
    G --> J["Invalid Value Checks"]
    G --> K["Schema Checks"]

    H --> L["Validation Results"]
    I --> L
    J --> L
    K --> L

    L --> M{"Record Classification"}

    M -->|Valid| N["Processed Records"]
    M -->|Rejected| O["Rejected Records"]

    N --> P["Processed Data Storage"]
    O --> Q["Rejected Data Storage"]

    D --> R["Incremental Audit"]
    R --> S["File and Transaction Tracking"]

    P --> T["Quality Reporting"]
    Q --> T
    S --> T

    T --> U["Monitoring and Execution Logs"]
```

## 4. Pipeline Stages

### Stage 1: Data Ingestion

The ingestion layer reads financial transaction CSV files from the configured input directories.

Responsibilities:
- Identify incoming files.
- Read transaction records.
- Prepare data for processing.
- Support initial and incremental batches.

### Stage 2: Batch Management

The batch management layer organises incoming files into processing units.

Responsibilities:
- Identify batch inputs.
- Track batch execution.
- Coordinate processing.
- Support incremental execution.

### Stage 3: Data Preparation and Normalisation

The pipeline prepares records before validation.

Responsibilities:
- Standardise supported text values.
- Apply configured normalisation rules.
- Prepare fields for validation.
- Preserve the intended meaning of transaction values.

### Stage 4: Data Quality Validation

The validation layer applies configurable rules.

Checks include:
- Missing required values.
- Duplicate transaction identifiers.
- Invalid dates and values.
- Unsupported categories and statuses.
- Schema-related issues.

### Stage 5: Record Classification

Records are separated according to validation outcomes.

| Output | Description |
|---|---|
| Valid records | Records that pass configured validation rules |
| Rejected records | Records that fail one or more required validation rules |

### Stage 6: Incremental Processing

The incremental layer tracks processed files and previously accepted transaction IDs.

Responsibilities:
- File hash tracking.
- Duplicate file detection.
- Cross-batch transaction auditing.
- Idempotent processing behaviour.

### Stage 7: Data Storage

The local implementation stores:
- Valid transaction CSV outputs.
- Rejected transaction CSV outputs.
- DuckDB analytical tables.
- Audit and execution information.

### Stage 8: Reporting and Monitoring

The reporting layer generates quality and execution information.

Examples include:
- Batch-level record counts.
- Valid and rejected record counts.
- Processing duration.
- Quality failures.
- Alert records.

## 5. Main Project Components

| Component | Location | Responsibility |
|---|---|---|
| Ingestion | `src/ingestion/` | Read and prepare source files |
| Orchestration | `src/orchestration/` | Coordinate pipeline execution |
| Processing | `src/processing/` | Transform and process records |
| Validation | `src/validation/` | Apply data quality checks |
| Incremental loading | `src/incremental/` | Track files and transactions |
| Reporting | `src/reporting/` | Generate quality reports |
| Monitoring | `src/monitoring/` | Capture metrics and alerts |
| Common utilities | `src/common/` | Shared project functionality |

## 6. Configuration

The pipeline uses configuration files to separate processing rules from application logic.

| File | Responsibility |
|---|---|
| `config/pipeline_config.yaml` | Pipeline settings |
| `config/quality_rules.yaml` | Validation and normalisation rules |
| `config/logging_config.yaml` | Logging settings |

## 7. Input and Output Structure

```text id="7q8l6z"
data/
│
├── raw/
│   ├── initial/
│   └── incremental/
│
├── processed/
│   └── Valid transaction files
│
└── rejected/
    └── Rejected transaction files

reports/
│
├── data_quality/
│   └── Batch quality reports
│
└── execution_logs/
    ├── pipeline_events.jsonl
    ├── pipeline_metrics.jsonl
    ├── pipeline_alerts.jsonl
    └── processed_transaction_ids.json
```

## 8. Historical Processing Results

The recorded development run processed:

| Metric | Result |
|---|---:|
| Total received records | 1,000,000 |
| Valid records | 880,474 |
| Rejected records | 119,526 |
| Recorded automated tests passing | 162 |

The results represent the historical development execution.

## 9. Error Handling

The pipeline uses validation outcomes, logging and reporting to help identify processing problems.

Important considerations include:
- Invalid records are separated from accepted records.
- Execution events are recorded.
- Processing metrics are retained.
- Duplicate transaction IDs are handled through audit logic.
- Unexpected processing failures should be investigated through logs and test results.

## 10. AWS Architecture Mapping

The proposed AWS design maps pipeline stages to managed services:

| Pipeline stage | Proposed AWS service |
|---|---|
| Raw file ingestion | Amazon S3 |
| Event triggering | Amazon S3 Events |
| Data ingestion | AWS Lambda |
| Data validation | AWS Lambda |
| Data storage | Amazon S3 |
| Metadata management | AWS Glue Data Catalog |
| Analytical querying | Amazon Athena |
| Monitoring | Amazon CloudWatch |
| Access control | AWS IAM |

These integrations are proposed architecture components and have not been deployed as live AWS infrastructure.

## 11. Conclusion

The pipeline provides an end-to-end implementation of financial transaction ingestion, data quality validation, incremental processing, record separation and monitoring.

Its modular design supports maintainability, automated testing and future integration with a serverless AWS architecture.