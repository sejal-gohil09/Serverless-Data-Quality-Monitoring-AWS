# Incremental Data Loading

## 1. Overview

Incremental loading is the process of ingesting and processing new or changed data without repeatedly processing the entire historical dataset.

This project implements incremental batch processing for financial transaction data.

It uses file-level tracking and transaction-level auditing to support controlled processing and prevent previously accepted transactions from being accepted again.

## 2. Objectives

The incremental loading framework aims to:

- Process new transaction batches independently.
- Avoid unnecessary reprocessing of completed files.
- Detect previously processed files.
- Identify duplicate transaction IDs across batches.
- Preserve previously accepted transaction records.
- Maintain processing audit information.
- Generate batch-level execution and quality reports.

## 3. Incremental Processing Architecture

```mermaid id="b5x7cn"
flowchart TD
    A["Incoming Transaction Batch"] --> B["Calculate File Hash"]
    B --> C{"File Already Processed?"}

    C -->|Yes| D["Skip or Handle Duplicate File"]
    C -->|No| E["Load Transaction Data"]

    E --> F["Run Data Quality Validation"]
    F --> G["Check Existing Transaction Audit"]

    G --> H["Separate Valid and Rejected Records"]

    H --> I["Write Processed Output"]
    H --> J["Write Rejected Output"]

    I --> K["Update Transaction Audit"]
    J --> L["Generate Quality Report"]

    K --> M["Record Batch Execution"]
    L --> M
```

## 4. File-Level Tracking

The pipeline uses file-level tracking to identify previously processed input files.

A file hash is used to identify file content.

The intended processing behaviour is:

1. Read the incoming file.
2. Calculate its hash.
3. Check whether the file has already been processed.
4. Skip or handle previously processed files according to the pipeline logic.
5. Process new files.
6. Record the processing outcome.

This helps reduce unnecessary repeated processing.

## 5. Transaction-Level Auditing

File-level tracking alone cannot detect duplicate transaction IDs across different files.

The project therefore maintains a transaction audit containing previously accepted transaction identifiers.

The audit process:

1. Load existing accepted transaction IDs.
2. Extract transaction IDs from the incoming batch.
3. Identify IDs already present in the audit.
4. Reject newly arriving records with previously accepted IDs.
5. Add newly accepted IDs to the audit.

## 6. Duplicate Handling Strategy

The project distinguishes between two types of duplicates.

| Scenario | Handling |
|---|---|
| Duplicate transaction IDs within the same batch | Quarantine all occurrences |
| Transaction ID already accepted in an earlier batch | Reject the newly arriving duplicate |
| New unique transaction ID | Continue through validation |
| Previously processed input file | Avoid unnecessary reprocessing |

Previously accepted records are preserved. The pipeline does not retroactively quarantine historical accepted records when a later batch introduces the same transaction ID.

## 7. Idempotency

Idempotency helps ensure that repeated processing attempts do not incorrectly create duplicate accepted records.

The project supports this through:

- File hash tracking.
- Processed-file audit information.
- Transaction-level duplicate detection.
- Incremental audit updates.

The intended behaviour is that previously processed input should not be treated as new data simply because it is encountered again.

## 8. Processing Results

The project processed the following historical batches during development:

| Batch | Received records | Valid records | Rejected records |
|---|---:|---:|---:|
| Initial | 48,000 | 629 | 47,371 |
| Batch 001 | 100,000 | 91,657 | 8,343 |
| Batch 002 | 100,000 | 92,363 | 7,637 |
| Batch 003 | 150,000 | 138,900 | 11,100 |
| Batch 004 | 200,000 | 185,004 | 14,996 |
| Batch 005 | 200,000 | 184,903 | 15,097 |
| Batch 006 | 202,000 | 187,018 | 14,982 |
| **Total** | **1,000,000** | **880,474** | **119,526** |

These are recorded historical pipeline results, not a guarantee that a fresh execution will produce identical results under different input conditions.

## 9. Audit Outputs

The project stores incremental processing information in the execution log directory.

Important files include:

| File | Purpose |
|---|---|
| `processed_transaction_ids.json` | Tracks previously accepted transaction IDs |
| `pipeline_events.jsonl` | Records pipeline events |
| `pipeline_metrics.jsonl` | Stores execution metrics |
| `pipeline_alerts.jsonl` | Stores generated alert records |

## 10. AWS Deployment Mapping

The proposed AWS implementation could use:

| Requirement | AWS design |
|---|---|
| Incoming batch storage | Amazon S3 |
| Event-driven processing | S3 event notifications |
| Batch processing | AWS Lambda |
| Processed-file tracking | Persistent audit storage |
| Transaction audit | Persistent audit storage |
| Monitoring | Amazon CloudWatch |

A production deployment would need a suitable persistent audit store and concurrency controls to prevent simultaneous executions from incorrectly updating the same audit state.

## 11. Limitations

- Transaction auditing depends on the configured unique key.
- File hashing identifies file content, not business-level transaction uniqueness.
- Historical accepted records are preserved when later duplicates arrive.
- Production concurrency and retry behaviour require additional cloud deployment testing.
- Live AWS incremental processing has not been deployed.

## 12. Conclusion

The incremental loading framework supports batch-based ingestion, file-level tracking and cross-batch transaction auditing.

These capabilities help maintain data consistency and provide a foundation for future event-driven serverless processing.