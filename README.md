# Serverless Data Quality Monitoring on AWS

### Automated Data Quality Validation · Incremental Processing · Event-Driven Pipeline · AWS Serverless Architecture

[![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Data%20Processing-Pandas-150458?logo=pandas)](https://pandas.pydata.org/)
[![DuckDB](https://img.shields.io/badge/Analytics-DuckDB-yellow?logo=duckdb)](https://duckdb.org/)
[![AWS](https://img.shields.io/badge/AWS-Target%20Architecture-orange?logo=amazonaws)](https://aws.amazon.com/)
[![Tests](https://img.shields.io/badge/Tests-162%20Passed-brightgreen?logo=pytest)](https://pytest.org/)
[![Ruff](https://img.shields.io/badge/Code%20Quality-Ruff-purple)](https://docs.astral.sh/ruff/)
[![GitHub Actions](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions)](https://github.com/features/actions)
[![Deployment](https://img.shields.io/badge/Execution-Local%20Implementation-lightgrey)](https://github.com/sejal-gohil09/Serverless-Data-Quality-Monitoring-AWS)

---

## Project Overview

This project demonstrates an automated data quality monitoring platform designed to identify, validate, track and isolate data quality issues in financial transaction datasets.

The solution implements a modular Python data engineering pipeline with configurable validation rules, incremental batch processing, duplicate detection, transaction-level auditing, rejection handling, monitoring and quality reporting.

The local implementation processes **1 million financial transaction records** across an initial dataset and six incremental batches. It separates valid and rejected records, tracks previously processed files and identifies duplicate transactions across batches.

The project also includes a proposed serverless AWS architecture using Amazon S3, AWS Lambda, AWS Glue Data Catalog, Amazon Athena, Amazon CloudWatch and AWS IAM.

> **Implementation note:** The Python pipeline is implemented and tested locally. AWS architecture and service designs are documented, but live AWS infrastructure has not been deployed or verified.

## Executive Summary

| Area | Implementation |
|---|---|
| Business domain | Financial transaction data quality |
| Processing approach | Initial and incremental batch processing |
| Data validation | Configurable multi-layer quality framework |
| Duplicate management | Within-batch and cross-batch detection |
| Data handling | Separate valid and rejected outputs |
| Auditing | File-level and transaction-level audit tracking |
| Automation | Local file-watching and event-driven orchestration |
| Monitoring | Local reports, metrics, events and alert records |
| Cloud architecture | Proposed AWS serverless design |
| Testing | 162 automated tests passed |

## Business Problem

Financial transaction datasets can contain missing values, inconsistent formats, invalid business values, unexpected schemas and duplicate records.

Without automated validation and controlled rejection handling, these issues can affect downstream reporting, analytics and business decisions.

Common challenges include:

- Missing or incomplete transaction information.
- Invalid customer identifiers and transaction amounts.
- Inconsistent data formats and categorical values.
- Duplicate transactions within the same batch.
- Previously processed transactions appearing in later batches.
- Limited visibility into rejected records and processing outcomes.
- Difficulty tracing processing activity across multiple batches.

### Proposed Solution

This project implements a data quality framework that:

1. Ingests initial and incremental transaction files.
2. Normalises and standardises incoming data.
3. Applies configurable validation rules.
4. Separates accepted and rejected records.
5. Tracks processed files using SHA-256 hashes.
6. Audits transaction IDs across processing batches.
7. Generates quality reports, metrics and alert records.

The design follows a practical data engineering lifecycle:

**INGEST → NORMALISE → VALIDATE → QUARANTINE → AUDIT → MONITOR**

## Project at a Glance

| Capability | Description |
|---|---|
| Automated ingestion | Local file watcher detects incoming incremental files |
| Data quality framework | Configurable validation rules for financial transaction records |
| Incremental processing | Processes an initial dataset followed by six additional batches |
| Idempotency | SHA-256 file hash tracking prevents repeat file processing |
| Duplicate detection | Identifies duplicate transaction IDs within and across batches |
| Rejection management | Separates invalid records for investigation |
| Auditability | Maintains processing and transaction-level audit information |
| Observability | Generates local execution metrics, events and quality reports |
| Cloud direction | Proposed AWS serverless architecture |

---

## 1. System Architecture

The project separates the implemented local processing pipeline from the proposed AWS deployment architecture.

### 1.1 Implemented Local Data Quality Pipeline

The local implementation uses modular Python components to coordinate ingestion, validation, incremental processing, record separation, auditing and monitoring.

```mermaid
flowchart TD
    A["Financial Transaction CSV Files"] --> B["File Ingestion"]
    B --> C["Batch Manager"]
    C --> D["Pipeline Orchestrator"]

    D --> E["Data Normalisation"]
    E --> F["Data Quality Validation"]

    F --> G["Missing Value Checks"]
    F --> H["Duplicate Detection"]
    F --> I["Invalid Value Checks"]
    F --> J["Schema Validation"]

    G --> K["Validation Results"]
    H --> K
    I --> K
    J --> K

    K --> L{"Record Quality Decision"}

    L -->|Valid| M["Clean Records"]
    L -->|Rejected| N["Rejected Records"]

    M --> O["Processed Data Outputs"]
    N --> P["Quarantine Outputs"]

    D --> Q["Incremental Processing"]
    Q --> R["SHA-256 File Hash Tracking"]
    Q --> S["Cross-Batch Transaction Audit"]

    D --> T["Monitoring and Reporting"]
    T --> U["Quality Reports"]
    T --> V["Execution Metrics and Events"]
    T --> W["Alert Records"]
```

### Architecture Components

| Component | Responsibility |
|---|---|
| File ingestion | Reads initial and incremental transaction files |
| Batch manager | Organises incoming files into processing batches |
| Pipeline orchestrator | Coordinates pipeline execution |
| Normalisation | Standardises incoming data |
| Validation framework | Applies configurable data quality rules |
| Rejection handling | Separates valid and rejected records |
| Incremental processing | Tracks previously processed files and transactions |
| Audit layer | Records processing and transaction-level information |
| Monitoring | Produces quality reports, metrics and alert records |

### 1.2 Proposed AWS Serverless Architecture

The target architecture maps the local pipeline capabilities to managed AWS services.

```mermaid
flowchart TD
    A["Incoming Transaction Files"] --> B["Amazon S3 - Raw Data"]

    B --> C["S3 Object Created Event"]
    C --> D["AWS Lambda - Ingestion Handler"]
    D --> E["AWS Lambda - Validation Handler"]

    E --> F["Configurable Data Quality Rules"]
    F --> G{"Validation Outcome"}

    G -->|Valid| H["Amazon S3 - Valid Data"]
    G -->|Rejected| I["Amazon S3 - Rejected Data"]

    H --> J["AWS Glue Data Catalog"]
    I --> J

    J --> K["Amazon Athena"]
    K --> L["Quality Analysis and Reporting"]

    D --> M["Amazon CloudWatch"]
    E --> M
    L --> M

    M --> N["Monitoring and Alarms"]

    O["AWS IAM"] -.-> D
    O -.-> E
    O -.-> J
    O -.-> K
```

### AWS Service Responsibilities

| AWS Service | Intended Responsibility |
|---|---|
| Amazon S3 | Store raw, valid and rejected transaction files |
| AWS Lambda | Execute event-driven ingestion and validation |
| AWS Glue Data Catalog | Maintain metadata and table definitions |
| Amazon Athena | Query transaction data and analyse quality results |
| Amazon CloudWatch | Collect logs, metrics and monitoring alerts |
| AWS IAM | Manage service permissions and access control |

**Deployment status:** This architecture is a proposed target design. AWS service designs and Lambda-related code are maintained in the repository, but live AWS infrastructure has not been deployed or verified.

---

## 2. Data Processing Results

The local pipeline was tested using an initial financial transaction dataset and six incremental batches.

### 2.1 Overall Execution Results

| Metric | Verified Result |
|---|---:|
| Total records received | **1,000,000** |
| Valid records | **880,474** |
| Rejected records | **119,526** |
| Acceptance rate | **88.05%** |
| Rejection rate | **11.95%** |
| Automated tests passed | **162** |
| Ruff code quality checks | **Passed** |

### 2.2 Data Quality Distribution

The following chart represents the verified local processing results.

```mermaid
pie showData
    title Financial Transaction Processing Results
    "Valid Records - 88.05%" : 880474
    "Rejected Records - 11.95%" : 119526
```

Rejected records are intentionally retained in quarantine and included in the quality reporting process. They represent detected data quality issues rather than pipeline execution failures.

### 2.3 Incremental Batch Processing Results

| Batch | Received | Valid | Rejected |
|---|---:|---:|---:|
| Initial | 48,000 | 629 | 47,371 |
| Batch 001 | 100,000 | 91,657 | 8,343 |
| Batch 002 | 100,000 | 92,363 | 7,637 |
| Batch 003 | 150,000 | 138,900 | 11,100 |
| Batch 004 | 200,000 | 185,004 | 14,996 |
| Batch 005 | 200,000 | 184,903 | 15,097 |
| Batch 006 | 202,000 | 187,018 | 14,982 |
| **Total** | **1,000,000** | **880,474** | **119,526** |

### 2.4 Engineering Validation

- 162 automated tests passed across the project test suite.
- Ruff code quality checks completed successfully.
- Incremental file tracking and idempotency implemented.
- Transaction-level auditing and cross-batch duplicate detection implemented.
- Valid and rejected records stored separately.
- Batch-level data quality reports generated.
- Pipeline execution metrics, events and alert records generated locally.

> Results are from the recorded local development execution. They do not represent live AWS processing results.

---

## 3. Key Engineering Capabilities

### 3.1 Event-Driven Incremental Processing

A local file-watching workflow monitors the incremental data directory and triggers processing when new files arrive.

This reduces the need to manually execute the pipeline for every incoming batch.

**Implemented locally:**
- File monitoring.
- Detection of new incoming files.
- Automatic processing trigger.
- Batch-aware execution.

### 3.2 Multi-Layer Data Quality Framework

A configurable validation framework checks multiple dimensions of financial transaction data.

| Validation Area | Purpose |
|---|---|
| Schema validation | Check expected columns and data structure |
| Missing-value validation | Identify required fields with missing values |
| Customer ID validation | Check customer identifier validity |
| Transaction amount validation | Identify invalid transaction amounts |
| Categorical validation | Check permitted categorical values |
| Data normalisation | Standardise incoming data formats |
| Transaction date validation | Validate transaction date information |
| Duplicate validation | Detect duplicate transaction IDs and exact duplicate rows |

**Implementation status:** Implemented locally.

### 3.3 Intelligent Rejection and Quarantine

The pipeline separates valid and rejected records while retaining rejection information for auditing and investigation.

Duplicate handling includes:

- Duplicate transaction IDs within a batch are quarantined.
- Previously accepted transaction IDs are checked during incremental processing.
- Exact duplicate rows follow a keep-first policy.
- Subsequent identical rows are rejected.
- Rejected records remain available for investigation.

**Implementation status:** Implemented locally.

### 3.4 Incremental Processing and Idempotency

The pipeline processes an initial dataset followed by six incremental batches.

It uses file tracking and transaction-level auditing to manage repeat processing.

Key capabilities:

- Tracks previously processed files.
- Uses SHA-256 hashes for file-level idempotency.
- Maintains transaction-level audit information.
- Detects cross-batch duplicate transactions.
- Prevents previously processed files from being treated as new inputs.

**Implementation status:** Implemented locally.

### 3.5 Monitoring, Audit and Observability

The pipeline generates operational information to make processing behaviour and data quality results traceable.

- Batch-level quality reports.
- Processing metrics and execution logs.
- Structured pipeline event records.
- Quality alert records.
- Transaction-level audit information.

**Implementation status:** Implemented locally.

### 3.6 AWS Serverless Architecture Design

The repository documents how the local processing capabilities could be deployed using AWS managed services.

| Service | Target Capability |
|---|---|
| Amazon S3 | Raw, valid and rejected data storage |
| AWS Lambda | Event-driven ingestion and validation |
| AWS Glue Data Catalog | Metadata management |
| Amazon Athena | SQL-based quality analysis |
| Amazon CloudWatch | Logs, metrics and alarms |
| AWS IAM | Permissions and security |

**Implementation status:** Architecture and service designs documented; live AWS deployment not completed.

---

## 4. Technology Stack

The project uses a local-first technology stack for implementation and testing, with AWS services documented as the intended cloud architecture.

### 4.1 Implemented Technologies

| Category | Technology | Purpose |
|---|---|---|
| Programming Language | Python 3.13 | Pipeline implementation |
| Data Processing | Pandas | Data transformation and validation |
| Columnar Data Handling | PyArrow | Structured data processing |
| Local Analytics | DuckDB | Local analytical processing |
| Configuration | YAML | Configurable validation rules |
| Configuration | JSON | Structured configuration and reporting |
| Environment Management | Python dotenv | Local environment variables |
| Automated Testing | Pytest | Unit and integration testing |
| Code Quality | Ruff | Python linting |
| CI/CD | GitHub Actions | Automated repository workflows |
| Version Control | Git and GitHub | Source control |

### 4.2 Proposed AWS Technologies

| AWS Technology | Intended Purpose |
|---|---|
| Amazon S3 | Cloud data storage |
| AWS Lambda | Serverless processing |
| AWS Glue Data Catalog | Data cataloguing |
| Amazon Athena | SQL analytics |
| Amazon CloudWatch | Monitoring and alerting |
| AWS IAM | Access management |

> AWS services in this section describe the target architecture, not verified live integrations.

---

## 5. Development and Implementation Approach

The project follows a local-first development approach to build and test the core data quality pipeline without requiring deployed AWS infrastructure.

### Processing Lifecycle

```mermaid
flowchart LR
    A["Ingest"] --> B["Normalise"]
    B --> C["Validate"]
    C --> D["Quarantine"]
    D --> E["Audit"]
    E --> F["Monitor"]
```

### Development Principles

- Modular Python components.
- Configurable validation rules.
- Separation of processing and monitoring responsibilities.
- Incremental and repeatable batch execution.
- File-level and transaction-level auditing.
- Automated test coverage.
- Documented cloud architecture.
- Clear separation between implemented features and proposed AWS deployment.

---

## 6. Repository Structure

```text
Serverless-Data-Quality-Monitoring-AWS/
│
├── .github/
│   └── workflows/                 # GitHub Actions CI workflows
│
├── aws/
│   ├── athena/                    # Athena query and workgroup designs
│   ├── cloudwatch/                # Monitoring and alarm designs
│   ├── glue/                      # Glue Catalog schema designs
│   ├── iam/                       # IAM policies and security designs
│   ├── lambda/                    # Lambda handler code and designs
│   └── s3/                        # S3 bucket and lifecycle designs
│
├── config/                        # Pipeline and quality configurations
│
├── data/
│   ├── raw/                       # Initial and incremental input data
│   ├── processed/                 # Validated transaction records
│   └── rejected/                  # Rejected transaction records
│
├── diagrams/                      # Architecture and workflow diagrams
│
├── docs/                          # Project and technical documentation
│
├── monitoring/                    # Local monitoring implementation
│
├── reports/
│   ├── data_quality/              # Batch quality reports
│   └── execution_logs/            # Pipeline events, metrics and audit logs
│
├── sql/
│   ├── athena/                    # AWS Athena analytical queries
│   └── duckdb/                    # Local DuckDB SQL scripts
│
├── src/
│   ├── common/
│   ├── data_generation/
│   ├── incremental/
│   ├── ingestion/
│   ├── monitoring/
│   ├── orchestration/
│   ├── processing/
│   ├── reporting/
│   └── validation/
│
├── tests/                         # Automated unit and integration tests
│
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

The repository separates application code, configuration, test suites, documentation, SQL scripts, AWS service designs and generated pipeline outputs.

**Note:** Generated datasets and execution outputs are excluded from version control where configured in `.gitignore`. Some local output directories may therefore not appear in the GitHub repository.

---

## 7. Running the Project Locally

### Prerequisites

- Python 3.13 or a compatible version.
- Git.
- Windows PowerShell, Command Prompt or another terminal.
- The project repository cloned or downloaded locally.

### Step 1: Clone the Repository

```bash
git clone https://github.com/sejal-gohil09/Serverless-Data-Quality-Monitoring-AWS.git
cd Serverless-Data-Quality-Monitoring-AWS
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Step 4: Configure Environment Variables

Copy `.env.example` to `.env` if the local configuration requires it.

Do not commit `.env` files, credentials or secrets to GitHub.

### Step 5: Run the Pipeline

```bash
python -m src.orchestration.local_runner
```

### Step 6: Run Automated Tests

```bash
python -m pytest -v
```

### Step 7: Run Code Quality Checks

```bash
ruff check .
```

### Expected Outputs

The local pipeline generates:

| Output | Location |
|---|---|
| Validated transaction files | `data/processed/` |
| Rejected transaction files | `data/rejected/` |
| Data quality reports | `reports/data_quality/` |
| Pipeline events and metrics | `reports/execution_logs/` |
| Audit records | `reports/execution_logs/` |

> This guide describes local execution. It does not deploy AWS infrastructure or create AWS resources.

---

## 8. Testing and Code Quality

The project includes automated tests covering the main data processing, validation, incremental processing and monitoring components.

### Test Coverage Areas

- Data ingestion and file handling.
- Data quality validation.
- Missing-value and duplicate detection.
- Data normalisation.
- Incremental processing and transaction auditing.
- Pipeline orchestration.
- Reporting and monitoring.
- Configuration handling.

### Verified Test Results

| Check | Result |
|---|---|
| Automated tests | **162 passed** |
| Ruff code quality | **Passed** |
| Incremental audit tests | **Passed** |
| Pipeline orchestration tests | **Passed** |

### Run Tests

```bash
python -m pytest -v
```

### Run Ruff

```bash
ruff check .
```

These results reflect local development test execution, not validation of a live AWS deployment.

---

## 9. Future Enhancements

The following improvements could extend the project towards a production-ready AWS implementation:

- Deploy ingestion and validation workflows using AWS Lambda.
- Configure Amazon S3 event notifications for automated file ingestion.
- Integrate AWS Glue Data Catalog for metadata discovery.
- Run analytical quality checks using Amazon Athena.
- Configure CloudWatch dashboards, metrics and alarms.
- Implement automated alert notifications using Amazon SNS.
- Add infrastructure as code using AWS CloudFormation or Terraform.
- Introduce dead-letter queues and retry handling for failed event processing.
- Add integration tests against deployed AWS services.
- Implement automated deployment through GitHub Actions with secure AWS authentication.

### Current Limitations

- AWS infrastructure has not been deployed.
- AWS service integrations are documented as a target design.
- Pipeline execution and test results are from the local environment.
- Production-scale performance and AWS operating costs have not been measured.

These enhancements represent potential future work, not completed project functionality.

---

## 10. Project Documentation

Detailed technical documentation is available in the `docs/` directory.

| Document | Description |
|---|---|
| [Project Overview](docs/project_overview.md) | Project objectives, scope and business value |
| [Architecture](docs/architecture.md) | Local implementation and proposed AWS architecture |
| [AWS Service Mapping](docs/aws_service_mapping.md) | Mapping between local components and AWS services |
| [Business Requirements](docs/business_requirements.md) | Business objectives and functional requirements |
| [Data Dictionary](docs/data_dictionary.md) | Transaction fields and data definitions |
| [Data Quality Framework](docs/data_quality_framework.md) | Validation rules and quality dimensions |
| [Pipeline Documentation](docs/pipeline_documentation.md) | End-to-end pipeline workflow |
| [Incremental Loading](docs/incremental_loading.md) | Batch processing and transaction auditing |
| [Event-Driven Processing](docs/event_driven_processing.md) | Proposed event-driven AWS workflow |
| [Security and IAM](docs/security_and_iam.md) | Security principles and access control |
| [Cost Analysis](docs/cost_analysis.md) | Local and potential AWS cost considerations |
| [Deployment Guide](docs/deployment_guide.md) | Local setup and proposed AWS deployment |
| [Troubleshooting](docs/troubleshooting.md) | Common issues and troubleshooting guidance |

---

## 11. License

This project is available under the license specified in the [`LICENSE`](LICENSE) file.

---

## 12. Project Status

| Component | Status |
|---|---|
| Python data quality pipeline | Implemented |
| Incremental batch processing | Implemented |
| Transaction-level audit | Implemented |
| Monitoring and reporting | Implemented locally |
| Automated testing | 162 tests passed |
| Code quality checks | Passed |
| AWS architecture and service designs | Documented |
| Live AWS deployment | **Not deployed** |

### Project Summary

This project demonstrates practical data engineering capabilities in:

- Python-based ETL and data processing.
- Automated data quality validation.
- Incremental batch processing and idempotency.
- Duplicate detection and transaction auditing.
- Data rejection and quarantine management.
- SQL analytics and local data processing.
- Automated testing and code quality.
- Monitoring and observability.
- AWS serverless architecture design.

**The local pipeline is implemented and tested. The AWS deployment remains a documented target architecture.**
