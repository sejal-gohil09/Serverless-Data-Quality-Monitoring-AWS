# Business Requirements

## 1. Business Problem

Financial transaction datasets can contain missing values, duplicate transactions, invalid values and inconsistent data formats.

If these issues are not identified before analytical processing, they can reduce reporting accuracy, create unreliable business insights and increase manual data-cleaning effort.

This project addresses these challenges through an automated data quality monitoring pipeline.

## 2. Business Objectives

The project aims to:

- Automate data quality validation for incoming financial transaction batches.
- Identify missing, duplicate and invalid records.
- Separate valid records from rejected records.
- Support incremental processing of new data.
- Maintain transaction-level audit information.
- Generate quality reports and operational metrics.
- Provide a design for future serverless AWS deployment.

## 3. Functional Requirements

| ID | Requirement | Expected behaviour |
|---|---|---|
| FR-01 | Data ingestion | Read initial and incremental transaction files |
| FR-02 | Null validation | Identify missing values in required fields |
| FR-03 | Duplicate detection | Identify duplicate transaction IDs |
| FR-04 | Value validation | Detect invalid transaction values |
| FR-05 | Data normalisation | Standardise supported inconsistent values |
| FR-06 | Record separation | Separate valid and rejected records |
| FR-07 | Incremental processing | Process new batches without reprocessing completed files |
| FR-08 | Transaction auditing | Track previously accepted transaction IDs |
| FR-09 | Quality reporting | Generate batch-level validation reports |
| FR-10 | Monitoring | Record execution metrics, events and alerts |

## 4. Non-Functional Requirements

| Category | Requirement |
|---|---|
| Reliability | Maintain processing and audit information |
| Scalability | Support additional transaction batches |
| Maintainability | Use modular Python components |
| Configurability | Keep validation rules in configuration files |
| Observability | Record execution metrics and quality outcomes |
| Security | Follow least-privilege access principles in the AWS design |
| Testability | Provide automated tests for core functionality |
| Cost awareness | Prefer local and open-source execution during development |

## 5. Data Quality Requirements

The pipeline focuses on the following quality dimensions:

| Dimension | Description |
|---|---|
| Completeness | Required fields should contain