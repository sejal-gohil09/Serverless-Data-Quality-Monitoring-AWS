# Project Overview

## 1. Project Title

**Serverless Data Quality Monitoring on AWS**

Automated Financial Transaction Validation, Incremental Processing and Monitoring.

## 2. Introduction

Financial transaction datasets frequently contain missing values, duplicate records, invalid formats and inconsistent information.

These problems can affect downstream analytics, reporting accuracy and business decision-making.

This project implements a modular data quality monitoring pipeline that automatically validates incoming financial transaction batches, separates valid and rejected records, tracks incremental processing and generates monitoring reports.

The solution is designed around a serverless AWS architecture, with a locally implemented and tested Python pipeline.

## 3. Project Objectives

The main objectives are to:

- Automate financial transaction data quality checks.
- Identify missing, duplicate and invalid records.
- Standardise supported inconsistent values.
- Separate valid and rejected transaction records.
- Support incremental batch processing.
- Maintain transaction-level audit information.
- Generate quality reports and execution metrics.
- Design a scalable serverless AWS deployment architecture.

## 4. Key Features

### Automated Data Quality Validation

Configurable checks identify missing values, duplicate transaction IDs, invalid values and schema-related issues.

### Data Normalisation

Supported inconsistent values are standardised before final validation and processing.

### Incremental Batch Processing

New transaction batches are processed using file-level tracking and transaction-level auditing.

### Duplicate Transaction Auditing

The pipeline detects duplicates within individual batches and across previously processed batches.

### Valid and Rejected Data Separation

Accepted and rejected records are stored separately to support downstream processing and investigation.

### Monitoring and Reporting

The pipeline generates execution logs, data quality reports, metrics and alert records.

### Automated Testing

The project includes automated tests and code quality checks to verify core pipeline functionality.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Pipeline implementation |
| pandas | Data manipulation and validation |
| DuckDB | Local analytical storage and SQL queries |
| SQL | Data analysis and quality queries |
| PyYAML | Configuration management |
| pytest | Automated testing |
| Ruff | Code quality and linting |
| Amazon S3 | Proposed raw and processed data storage |
| AWS Lambda | Proposed serverless processing |
| AWS Glue Data Catalog | Proposed metadata management |
| Amazon Athena | Proposed analytical querying |
| Amazon CloudWatch | Proposed monitoring and alerting |
| AWS IAM | Proposed access control |

## 6. Dataset Overview

The project uses financial transaction CSV datasets containing intentionally introduced data quality issues.

The development dataset consists of:

- One initial batch.
- Six incremental batches.
- 1,000,000 total input records.

The historical processing results are:

| Metric | Records |
|---|---:|
| Total received | 1,000,000 |
| Valid | 880,474 |
| Rejected | 119,526 |

## 7. Architecture

The project has two architecture layers:

**Implemented architecture:** A local Python pipeline using CSV files, pandas, DuckDB and local monitoring components.

**Proposed cloud architecture:** An AWS serverless design using S3, Lambda, Glue Data Catalog, Athena, CloudWatch and IAM.

The AWS architecture has been documented but live AWS deployment has not been completed.

## 8. Business Value

The project demonstrates how automated data quality controls can:

- Reduce manual data-cleaning effort.
- Improve the reliability of analytical datasets.
- Identify data quality problems earlier.
- Maintain traceability across incremental batches.
- Support consistent processing outcomes.
- Provide visibility into pipeline execution and data quality.

## 9. Project Validation

The recorded development checks include:

| Validation | Result |
|---|---|
| Automated pytest suite | 162 passed |
| Ruff code quality checks | Passed |
| Incremental processing | Implemented |
| Transaction-level audit | Implemented |
| Quality reporting | Implemented |
| AWS infrastructure deployment | Not deployed |

## 10. Project Scope

**Implemented:**
- Local financial transaction processing.
- Configurable data quality validation.
- Data normalisation.
- Incremental batch processing.
- Duplicate transaction auditing.
- Local monitoring and reporting.
- Automated tests.

**Proposed:**
- S3 event-triggered ingestion.
- Lambda-based serverless execution.
- Glue Data Catalog integration.
- Athena analytical queries.
- CloudWatch dashboards and alarms.

## 11. Conclusion

This project demonstrates practical data engineering capabilities across ingestion, transformation, data quality validation, incremental processing, SQL analytics, monitoring and automated testing.

It also provides a documented architecture for future serverless deployment on AWS.