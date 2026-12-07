# AWS Service Mapping

## 1. Purpose

This document maps the locally implemented data quality pipeline components to their intended AWS services. It describes how the solution could be deployed using a serverless AWS architecture.

The AWS mapping is a target design. Live AWS infrastructure has not been deployed or verified.

## 2. Service Mapping

| Pipeline capability | AWS service | Intended responsibility |
|---|---|---|
| Raw data storage | Amazon S3 | Store incoming financial transaction files |
| Event-driven ingestion | Amazon S3 Events | Trigger processing when a new object is uploaded |
| Data ingestion | AWS Lambda | Read and prepare incoming data |
| Data quality validation | AWS Lambda | Execute configured validation rules |
| Validated data storage | Amazon S3 | Store records that pass validation |
| Rejected data storage | Amazon S3 | Isolate records that fail validation |
| Metadata management | AWS Glue Data Catalog | Maintain database and table metadata |
| Data analysis | Amazon Athena | Query transaction data and quality results |
| Logging and monitoring | Amazon CloudWatch | Collect execution logs and monitoring metrics |
| Alerting | Amazon CloudWatch Alarms | Monitor configured thresholds and trigger notifications |
| Access control | AWS IAM | Apply permissions to AWS resources and services |

## 3. Local-to-AWS Component Mapping

| Local project component | AWS equivalent or integration |
|---|---|
| File ingestion modules | Amazon S3 and AWS Lambda |
| Pipeline orchestrator | AWS Lambda-based processing workflow |
| Validation modules | AWS Lambda validation handler |
| Processed CSV outputs | Amazon S3 valid-data prefix |
| Rejected CSV outputs | Amazon S3 rejected-data prefix |
| Local monitoring and metrics | Amazon CloudWatch |
| DuckDB analytical queries | Amazon Athena |
| Local schema definitions | AWS Glue Data Catalog |
| Local execution logs | Amazon CloudWatch Logs |
| Local configuration and rules | Lambda configuration and stored rule definitions |

## 4. Proposed S3 Data Organisation

```text
s3://<bucket-name>/
│
├── raw/
│   ├── initial/
│   └── incremental/
│
├── processed/
│   └── valid/
│
├── rejected/
│
└── reports/
```

The prefixes separate incoming files, validated records, rejected records and reporting outputs.

## 5. Event-Driven Processing Flow

1. A transaction file is uploaded to the S3 raw-data prefix.
2. An S3 object-created event invokes the ingestion Lambda function.
3. The ingestion handler prepares the incoming batch for validation.
4. The validation handler applies the configured data quality rules.
5. Valid and rejected records are routed to their respective S3 prefixes.
6. Glue Data Catalog metadata supports table discovery.
7. Athena queries the stored data for quality analysis.
8. CloudWatch collects logs and metrics for operational monitoring.

## 6. Security Considerations

- Apply least-privilege IAM permissions.
- Restrict S3 access to the required bucket and prefixes.
- Use separate execution roles for Lambda functions where appropriate.
- Avoid hardcoding credentials or sensitive configuration.
- Enable appropriate logging and monitoring.
- Review data retention and storage lifecycle policies before deployment.

## 7. Deployment Status

| Component | Status |
|---|---|
| Local Python ingestion and validation | Implemented |
| Incremental processing and transaction auditing | Implemented |
| Local quality reporting and monitoring | Implemented |
| AWS service architecture | Documented |
| AWS Lambda handler designs | Present in repository |
| Live S3 integration | Not deployed |
| Live Lambda integration | Not deployed |
| Glue and Athena integration | Not deployed |
| CloudWatch alarms and dashboards | Not deployed |

**Important:** The project demonstrates a locally executed and tested data quality pipeline, supported by an AWS serverless target architecture. The AWS service mapping describes the intended integration and should not be interpreted as evidence of a live AWS deployment.