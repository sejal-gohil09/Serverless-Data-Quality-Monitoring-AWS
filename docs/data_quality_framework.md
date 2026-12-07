# Data Quality Framework

## 1. Overview

The Data Quality Framework defines how incoming financial transaction records are validated, classified and monitored.

The framework is designed to identify incomplete, duplicated, invalid and inconsistent records before they are used for downstream analysis.

Validation rules are configurable and executed through the Python processing pipeline.

## 2. Data Quality Dimensions

| Dimension | Purpose | Example issue |
|---|---|---|
| Completeness | Identify missing required values | Missing transaction ID |
| Uniqueness | Identify duplicate transactions | Repeated transaction ID |
| Validity | Check values against defined rules | Invalid transaction date |
| Consistency | Standardise supported values | Different labels for the same status |
| Schema compliance | Check expected columns and structure | Missing required column |
| Data integrity | Check relationships and business constraints | Invalid transaction reference |

## 3. Validation Categories

### 3.1 Null Value Checks

Identify missing values in required fields.

Examples:
- Missing transaction identifiers.
- Missing transaction dates.
- Missing customer identifiers.
- Missing transaction amounts.

Records failing mandatory-field checks are rejected according to the configured rules.

### 3.2 Duplicate Detection

The framework supports two levels of duplicate detection.

**Within-batch duplicates:**
- Identify repeated transaction identifiers in the same batch.
- Quarantine all occurrences of duplicated identifiers.

**Across-batch duplicates:**
- Compare incoming transaction identifiers with the existing transaction audit.
- Reject newly arriving records whose identifiers have already been accepted.
- Preserve previously accepted records.

### 3.3 Invalid Value Checks

Validate transaction fields against configured rules.

Examples include:
- Invalid date values.
- Unsupported transaction categories.
- Unsupported transaction statuses.
- Invalid monetary values.
- Values that violate configured business constraints.

### 3.4 Data Normalisation

Normalisation standardises supported inconsistent values before final processing.

Examples include:
- Standardising account type labels.
- Converting supported status aliases into canonical values.
- Trimming unnecessary whitespace.
- Applying consistent text formatting.

Normalisation does not automatically make every record valid. Validation rules still determine whether a record can be accepted.

### 3.5 Schema Validation

Schema checks identify unexpected or missing fields and structural changes in incoming datasets.

The framework supports schema-related checks and reporting to help identify changes that may affect downstream processing.

## 4. Record Classification

The pipeline classifies records into two main output categories.

```mermaid
flowchart TD
    A["Incoming Transaction Records"] --> B["Apply Validation Rules"]
    B --> C{"All Required Checks Pass?"}
    C -->|Yes| D["Valid Records"]
    C -->|No| E["Rejected Records"]
    D --> F["Processed Output"]
    E --> G["Rejected Output and Quality Report"]
```

| Classification | Description |
|---|---|
| Valid | Records that pass the configured validation rules |
| Rejected | Records that fail one or more required validation rules |

Rejected records are kept separately to support investigation and reporting.

## 5. Incremental Quality Auditing

The framework maintains transaction-level audit information across batches.

The audit process:

1. Loads previously accepted transaction identifiers.
2. Extracts identifiers from the incoming batch.
3. Identifies identifiers that have already been processed.
4. Rejects newly arriving records with previously accepted identifiers.
5. Updates the audit with newly accepted identifiers.

This supports duplicate prevention across incremental batches.

## 6. Quality Metrics

The pipeline records metrics such as:

| Metric | Description |
|---|---|
| Received records | Total records received in a batch |
| Valid records | Records accepted after validation |
| Rejected records | Records rejected during validation |
| Rejection rate | Rejected records divided by received records |
| Processing duration | Time taken to process a batch |
| Quality failures | Number of records failing validation |
| Duplicate records | Records identified as duplicates |

Rejection rate is calculated as:

\[
\text{Rejection Rate (\%)} =
\frac{\text{Rejected Records}}{\text{Received Records}}
\times 100
\]

## 7. Reporting and Monitoring

The framework generates batch-level quality reports and execution information.

These outputs support:
- Reviewing validation outcomes.
- Investigating rejected records.
- Monitoring data quality trends.
- Tracking incremental processing.
- Identifying recurring quality problems.

The local implementation uses project reporting and monitoring modules. Amazon CloudWatch is part of the proposed AWS architecture.

## 8. Testing Strategy

Automated tests verify important framework behaviours, including:

- Null value detection.
- Duplicate detection.
- Invalid value validation.
- Data normalisation.
- Record classification.
- Incremental transaction auditing.
- Processing and reporting behaviour.

The project's automated test suite currently contains **162 passing tests**.

## 9. Limitations

- Validation depends on configured rules and available source fields.
- Normalisation supports defined aliases rather than every possible variation.
- Duplicate detection relies on transaction identifiers.
- Business-specific validation requirements may need additional rules.
- Live AWS monitoring and alerting have not been deployed.

## 10. Conclusion

The framework provides a configurable and testable approach to financial transaction data quality management.

It combines record-level validation, duplicate auditing, rejection handling and quality reporting to improve the reliability of downstream analytical datasets.