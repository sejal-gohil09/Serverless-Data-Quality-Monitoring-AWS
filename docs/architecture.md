# System Architecture

## 1. Overview

The Serverless Data Quality Monitoring project is designed to process financial transaction data through an automated pipeline that validates incoming records, separates valid and rejected data, tracks incremental processing and generates data quality reports.

The project has two architecture layers:

1. **Implemented local architecture:** A Python-based pipeline using DuckDB, CSV files and local monitoring.
2. **Proposed AWS architecture:** A serverless design using Amazon S3, AWS Lambda, AWS Glue, Amazon Athena, Amazon CloudWatch and AWS IAM.

These layers are documented separately to distinguish tested functionality from proposed cloud deployment.

## 2. High-Level Architecture

```mermaid
flowchart TB
    A["Financial Transaction Sources"] --> B["Data Ingestion"]
    B --> C["Batch Orchestration"]
    C --> D["Data Quality Validation"]

    D --> E{"Validation Result"}

    E -->|Valid| F["Processed Data"]
    E -->|Rejected| G["Rejected Data"]

    F --> H["Analytical Storage"]
    G --> I["Rejection Reports"]

    C --> J["Incremental Processing"]
    J --> K["Transaction Audit"]

    D --> L["Quality Metrics"]
    K --> L
    L --> M["Monitoring and Reporting"]
```

## 3. Implemented Local Architecture

The current implementation executes locally and uses Python modules to coordinate the pipeline.

| Layer | Implementation | Responsibility |
|---|---|---|
| Input | CSV transaction files | Provide initial and incremental batches |
| Ingestion | Python ingestion modules | Read and prepare incoming files |
| Orchestration | Pipeline orchestrator | Coordinate processing stages |
| Validation | Python validation modules | Check nulls, duplicates and invalid values |
| Processing | Python and pandas | Normalise and separate records |
| Incremental loading | Transaction audit modules | Track previously processed transactions |
| Storage | CSV files and DuckDB | Store processed data and analytical tables |
| Monitoring |