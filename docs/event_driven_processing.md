# Event-Driven Processing Architecture

## 1. Overview

Event-driven processing is an architectural approach where a system responds to events rather than relying exclusively on scheduled or manually initiated execution.

For this project, the target AWS design uses Amazon S3 object-created events to initiate processing when a new financial transaction file is uploaded.

The current implementation demonstrates batch-based processing locally. Live S3 event integration has not been deployed.

## 2. Business Objective

The event-driven design aims to:

- Reduce manual intervention when new files arrive.
- Initiate data processing automatically.
- Separate ingestion and validation responsibilities.
- Support incremental transaction batches.
- Capture execution information for monitoring.
- Provide a foundation for scalable serverless processing.

## 3. Proposed AWS Event Flow

```mermaid id="z3m4pv"
sequenceDiagram
    participant Source as Data Source
    participant S3 as Amazon S3
    participant Event as S3 Event Notification
    participant Ingest as Ingestion Lambda
    participant Validate as Validation Lambda
    participant Output as S3 Output
    participant Monitor as CloudWatch

    Source->>S3: Upload transaction file
    S3->>Event: Object-created event
    Event->>Ingest: Invoke ingestion handler
    Ingest->>Validate: Pass prepared batch
    Validate->>Output: Write valid and rejected data
    Ingest->>Monitor: Publish execution logs
    Validate->>Monitor: Publish validation metrics
```

This diagram represents the proposed cloud integration, not a verified live AWS workflow.

## 4. Event Trigger

The proposed trigger is an Amazon S3 object-created event.

Example event source:

```text
s3://<bucket-name>/raw/incremental/
```

When a new supported transaction file is uploaded to the configured prefix, S3 can send an event notification to the ingestion Lambda function.

The event configuration should restrict processing to the intended bucket and prefixes.

## 5. Processing Stages

### Stage 1: File Upload

A transaction CSV file arrives in the raw-data S3 prefix.

### Stage 2: Event Notification

Amazon S3 generates an object-created event notification.

### Stage 3: Ingestion

The ingestion Lambda handler receives the event and prepares the file for processing.

### Stage 4: Validation

The validation handler applies configured data quality rules.

### Stage 5: Record Routing

- Valid records are written to the processed-data prefix.
- Rejected records are written to the rejected-data prefix.

### Stage 6: Monitoring

CloudWatch is intended to collect execution logs, metrics and operational alerts.

## 6. Reliability Considerations

Event-driven systems must account for repeated events, failures and unexpected processing conditions.

The proposed design should consider:

- Idempotent processing.
- Duplicate event handling.
- File-level hash tracking.
- Transaction-level duplicate auditing.
- Appropriate Lambda timeout and memory settings.
- Retry behaviour and failure handling.
- Dead-letter handling where appropriate.
- Monitoring and alerting.

An S3 event notification should not be assumed to provide exactly-once processing. The application must safely handle repeated notifications.

## 7. Incremental Processing

The local implementation supports incremental batch processing through file tracking and transaction auditing.

These mechanisms are important for the proposed event-driven design because a file may be delivered or processed more than once.

The processing logic should distinguish:
- Previously processed files.
- New transaction records.
- Previously accepted transaction IDs.
- Records rejected by validation.

## 8. Monitoring and Observability

The proposed AWS implementation uses CloudWatch to monitor:

| Monitoring area | Purpose |
|---|---|
| Lambda execution logs | Review processing behaviour |
| Invocation metrics | Track function activity |
| Error metrics | Identify failed executions |
| Duration metrics | Monitor execution time |
| Quality metrics | Track valid and rejected records |
| Alarms | Notify operators of configured failures |

The current local implementation generates execution events, metrics and alert records.

## 9. Security Considerations

- Restrict S3 event sources to approved buckets and prefixes.
- Apply least-privilege Lambda execution permissions.
- Avoid exposing sensitive transaction data in logs.
- Protect stored transaction files.
- Validate incoming object names and file formats.
- Avoid hardcoded credentials.

## 10. Current Implementation Versus Target Design

| Capability | Status |
|---|---|
| Local initial and incremental batch processing | Implemented |
| Local validation and record routing | Implemented |
| File-level tracking | Implemented |
| Transaction-level duplicate auditing | Implemented |
| Local execution monitoring | Implemented |
| S3 event notifications | Not deployed |
| Automatic Lambda invocation from S3 | Not deployed |
| Live CloudWatch monitoring | Not deployed |

## 11. Conclusion

The project implements the core batch-processing and data quality logic locally.

The proposed event-driven AWS architecture demonstrates how incoming S3 files could initiate serverless ingestion and validation, with monitoring through CloudWatch.

Live event notifications and Lambda integrations remain future deployment work.