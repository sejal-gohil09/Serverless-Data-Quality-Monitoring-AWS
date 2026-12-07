# Serverless Data Quality Monitoring on AWS

\<p align="center">   \<strong>Automated Data Quality Validation | Incremental Processing | Serverless AWS Architecture\</strong> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.13-blue?logo=python](https://img.shields.io/badge/Python-3.13-blue?logo=python)" />   \<img src="[https://img.shields.io/badge/AWS-Architecture-orange?logo=amazonaws](https://img.shields.io/badge/AWS-Architecture-orange?logo=amazonaws)" />   \<img src="[https://img.shields.io/badge/Tests-162%20Passed-brightgreen?logo=pytest](https://img.shields.io/badge/Tests-162%20Passed-brightgreen?logo=pytest)" />   \<img src="[https://img.shields.io/badge/Code%20Quality-Ruff-purple](https://img.shields.io/badge/Code%20Quality-Ruff-purple)" />   \<img src="[https://img.shields.io/badge/Deployment-Local%20Simulation-lightgrey](https://img.shields.io/badge/Deployment-Local%20Simulation-lightgrey)" /> \</p>

## Project Overview

An automated data quality monitoring platform designed to identify, validate, track and isolate data quality issues in financial transaction datasets.

The project implements a modular Python data pipeline with configurable validation rules, incremental batch processing, duplicate detection, transaction-level auditing, rejection handling, monitoring and quality reporting.

The solution is designed around a serverless AWS architecture using Amazon S3, AWS Lambda, AWS Glue, Amazon Athena, Amazon CloudWatch and IAM.

## Project at a Glance

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>01 · Business Problem</h3>
      Financial transaction datasets often contain missing values, inconsistent formats, invalid business values and duplicate records. These issues can compromise downstream reporting and analytics.

      **Solution:** Automated validation, controlled record quarantine and data quality monitoring.
    </td>
    <td width="50%" valign="top">
      <h3>02 · Engineering Depth</h3>
      Goes beyond basic CSV validation through configurable quality rules, schema enforcement, data normalisation, duplicate management, incremental auditing and automated testing.

      **Focus:** An end-to-end data engineering workflow.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>03 · Automated Processing</h3>
      A local file watcher monitors the incremental data directory and triggers processing when new files arrive. The pipeline validates records, separates accepted and rejected data, and generates quality reports.

      **Approach:** Event-driven local orchestration.
    </td>
    <td width="50%" valign="top">
      <h3>04 · Incremental Scale</h3>
      Processes 1 million financial transaction records across an initial dataset and six incremental batches. Transaction-level auditing identifies previously accepted records and detects cross-batch duplicates.

      **Approach:** Batch-aware incremental processing.
    </td>
  </tr>
</table>

### 05 · Beyond Basic Data Validation

The project combines multiple stages of a practical data engineering lifecycle:

**INGEST → NORMALISE → VALIDATE → QUARANTINE → AUDIT → MONITOR**

Rather than simply identifying data errors, the platform manages the processing lifecycle, isolates invalid records and produces traceable quality results.

**Cloud Deployment Direction:** The proposed AWS architecture maps the pipeline capabilities to Amazon S3, AWS Lambda, AWS Glue Data Catalog, Amazon Athena, Amazon CloudWatch and AWS IAM. Live AWS infrastructure has not yet been deployed or verified.

## 1. Implemented Pipeline Architecture

The current implementation follows a modular, event-driven data processing design. It supports initial ingestion, incremental batch processing, configurable data quality validation, record separation, transaction auditing and monitoring.

```mermaid
flowchart TD
    A["Financial Transaction CSV Files"] --> B["File Ingestion"]
    B --> C["Batch Manager"]
    C --> D["Pipeline Orchestrator"]

    D --> E["Data Quality Validation"]

    E --> F["Null Checks"]
    E --> G["Duplicate Checks"]
    E --> H["Invalid Value Checks"]
    E --> I["Schema and Freshness Checks"]

    F --> J["Validation Results"]
    G --> J
    H --> J
    I --> J

    J --> K{"Record Quality Decision"}

    K -->|Valid| L["Clean Records"]
    K -->|Rejected| M["Rejected Records"]

    L --> N["Processed CSV Outputs"]
    M --> O["Rejected CSV Outputs"]

    D --> P["Incremental Processing"]
    P --> Q["Idempotency and File Hash Tracking"]
    P --> R["Cross-Batch Transaction Audit"]

    D --> S["Monitoring and Metrics"]
    S --> T["Quality Reports and Alerts"]
```

**Architecture notes:**

- **Ingestion:** Reads initial transaction files and incoming incremental batches.
- **Orchestration:** Coordinates processing and validation.
- **Validation:** Applies configurable data quality rules.
- **Record handling:** Separates valid and rejected records.
- **Incremental processing:** Tracks processed batches and previously accepted transaction IDs.
- **Monitoring:** Produces pipeline metrics, quality reports and alert records.

This diagram describes the locally implemented pipeline. AWS service integration is documented separately as the target architecture.

## 2. Proposed AWS Serverless Architecture

The target AWS design uses managed and serverless services to support scalable transaction ingestion, automated validation, data discovery, querying and monitoring.

```mermaid
flowchart TD
    A["Financial Transaction Files"] --> B["Amazon S3 - Raw Data"]
    B --> C["S3 Object Created Event"]
    C --> D["AWS Lambda - Ingestion Handler"]
    D --> E["AWS Lambda - Validation Handler"]

    E --> F["Data Quality Rules"]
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

| AWS service | Intended responsibility |
|---|---|
| Amazon S3 | Store raw, valid and rejected transaction files |
| AWS Lambda | Execute ingestion, validation and alert handling |
| AWS Glue Data Catalog | Maintain metadata and table definitions |
| Amazon Athena | Query transaction data and analyse quality results |
| Amazon CloudWatch | Collect logs, metrics and monitoring alerts |
| AWS IAM | Control service permissions and access |

**Deployment status:** This is the proposed AWS architecture. The corresponding service designs and Lambda handler code are maintained in the repository, but live AWS infrastructure has not been deployed or verified.

## 3. Project Results

The local pipeline was tested using one initial financial transaction dataset and six incremental batches.

### Overall Processing Results

\<p align="center">   \<strong>Verified Local Execution Results\</strong> \</p>

\<table>   \<tr>     \<td align="center" width="50%" bgcolor="#163B65">       \<h1>\<font color="#FFFFFF">1,000,000\</font>\</h1>       \<strong>\<font color="#FFFFFF">RECORDS PROCESSED\</font>\</strong>       \<br/>       \<font color="#D6E8FF">Initial dataset + 6 incremental batches\</font>     \</td>     \<td align="center" width="50%" bgcolor="#176B45">       \<h1>\<font color="#FFFFFF">880,474\</font>\</h1>       \<strong>\<font color="#FFFFFF">VALID RECORDS\</font>\</strong>       \<br/>       \<font color="#D7F5E5">88.05% accepted\</font>     \</td>   \</tr>   \<tr>     \<td align="center" width="50%" bgcolor="#A64B16">       \<h1>\<font color="#FFFFFF">119,526\</font>\</h1>       \<strong>\<font color="#FFFFFF">REJECTED RECORDS\</font>\</strong>       \<br/>       \<font color="#FFE5D2">11.95% quarantined\</font>     \</td>     \<td align="center" width="50%" bgcolor="#573B83">       \<h1>\<font color="#FFFFFF">162\</font>\</h1>       \<strong>\<font color="#FFFFFF">TESTS PASSED\</font>\</strong>       \<br/>       \<font color="#E9DFFF">Latest verified test run\</font>     \</td>   \</tr> \</table>

### Data Processing Outcome

\<table>   \<tr>     \<td align="center" width="50%" bgcolor="#176B45">       \<strong>\<font color="#FFFFFF">ACCEPTED\</font>\</strong>       \<h2>\<font color="#FFFFFF">88.05%\</font>\</h2>       \<font color="#D7F5E5">880,474 records\</font>     \</td>     \<td align="center" width="50%" bgcolor="#A64B16">       \<strong>\<font color="#FFFFFF">QUARANTINED\</font>\</strong>       \<h2>\<font color="#FFFFFF">11.95%\</font>\</h2>       \<font color="#FFE5D2">119,526 records\</font>     \</td>   \</tr> \</table>

Rejected records are deliberately retained in quarantine and reported as part of the data quality workflow. They represent detected data quality issues, not pipeline execution failures.


The dataset intentionally contains data quality issues. Rejected records represent records identified and isolated by the validation framework, rather than pipeline execution failures.

### Data Quality Distribution

The chart shows the proportion of records accepted and rejected by the local validation pipeline.

```mermaid
pie showData
    title Financial Transaction Processing Results
    "Valid Records (88.05%)" : 880474
    "Rejected Records (11.95%)" : 119526
```

Rejected records were intentionally isolated because they did not meet the configured data quality rules.

### Batch Processing Results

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

### Engineering Validation

- **162 automated tests passed** across the project test suite.
- Ruff code quality checks completed successfully.
- Incremental file tracking and idempotency implemented.
- Transaction-level auditing and cross-batch duplicate detection implemented.
- Valid and rejected records stored separately.
- Batch-level data quality reports generated.
- Pipeline execution metrics, events and alerts recorded locally.

<sub>Results are from the recorded local development execution. They do not represent live AWS processing results.</sub>

## 4. Key Features
## 4. Key Engineering Capabilities

The project demonstrates six important data engineering capabilities, combining automated local processing with a proposed AWS serverless deployment architecture.

### 1. Event-Driven Incremental Processing

A local file-watching workflow monitors the incremental data directory and automatically triggers processing when new files arrive, rather than requiring manual execution for every batch.

**Implementation status:** Implemented locally.

### 2. Multi-Layer Data Quality Framework

A configurable validation framework checks multiple dimensions of financial transaction data:

- Schema enforcement and expected column validation.
- Required fields and missing values.
- Customer ID and transaction amount validation.
- Allowed categorical values and data normalisation.
- Transaction date validation and freshness monitoring.
- Duplicate transaction IDs and exact duplicate rows.

**Implementation status:** Implemented locally.

### 3. Intelligent Rejection and Quarantine

The pipeline separates valid and rejected records, preserves rejection reports and applies different handling policies to different types of duplicates.

- Duplicate transaction IDs within a batch are quarantined.
- Previously accepted transaction IDs are checked during incremental processing.
- Exact duplicate rows use a keep-first policy, quarantining subsequent identical rows.
- Rejected records remain available for audit and investigation.

**Implementation status:** Implemented locally.

### 4. Incremental Processing and Idempotency

The pipeline processes an initial dataset followed by six incremental batches, using file tracking and transaction-level auditing to manage repeat processing.

- Tracks previously processed files.
- Uses file hashes for idempotency.
- Maintains an audit of accepted transaction IDs.
- Detects cross-batch duplicate transactions.
- Avoids counting previously processed transaction IDs as new records.

**Implementation status:** Implemented locally.

### 5. Monitoring, Audit and Observability

The pipeline generates operational information to make processing behaviour and data quality results traceable.

- Batch-level quality reports.
- Processing metrics and execution logs.
- Structured pipeline event records.
- Quality alert records.
- Transaction-level audit information.

**Implementation status:** Implemented locally.

### 6. AWS Serverless Architecture

The project includes a proposed AWS architecture designed to map the local pipeline capabilities to managed AWS services.

| AWS service | Intended responsibility |
|---|---|
| Amazon S3 | Store incoming, valid and rejected data |
| AWS Lambda | Event-driven ingestion and validation |
| AWS Glue Data Catalog | Maintain dataset metadata |
| Amazon Athena | Run SQL-based quality analysis |
| Amazon CloudWatch | Monitor execution, metrics and alarms |
| AWS IAM | Manage permissions and access control |

## 5. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.13 |
| Data Processing | Pandas, PyArrow |
| Local Data Warehouse | DuckDB |
| Data Storage Design | Amazon S3 |
| Serverless Compute Design | AWS Lambda |
| Metadata Management Design | AWS Glue Data Catalog |
| SQL Analytics Design | Amazon Athena |
| Monitoring Design | Amazon CloudWatch |
| Security Design | AWS IAM |
| Configuration | YAML, JSON, Python dotenv |
| Testing | Pytest |
| Code Quality | Ruff |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |

### Development Approach

The project uses a local-first implementation to develop and test the data quality pipeline without requiring paid AWS infrastructure.

AWS services are documented as the intended deployment architecture. They have not been presented as live integrations or deployed resources.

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
│   ├── lambda/                    # AWS Lambda handler implementations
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

**Note:** Generated datasets and execution outputs are excluded from version control where configured in `.gitignore`.

## 7. Running the Project Locally

### Prerequisites

- Python 3.13 or compatible version.
- Git.
- Windows PowerShell, Command Prompt, or a terminal.
- The project repository cloned or downloaded locally.

### Step 1: Clone the Repository

```bash
git clone <your-github-repository-url>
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

Do not commit `.env` or credentials to GitHub.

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

- Validated transaction files under `data/processed/`.
- Rejected transaction files under `data/rejected/`.
- Data quality reports under `reports/data_quality/`.
- Pipeline events, metrics and audit records under `reports/execution_logs/`.

**Execution note:** This guide describes local execution. It does not deploy AWS infrastructure or create AWS resources.

## 8. Testing and Code Quality

The project includes automated tests covering the main data processing and monitoring components.

### Test Coverage Areas

- Data ingestion and file handling.
- Data quality validation.
- Null and duplicate detection.
- Data normalisation.
- Incremental processing and transaction auditing.
- Pipeline orchestration.
- Reporting and monitoring.
- Configuration handling.

### Test Results

| Check | Result |
|---|---|
| Automated tests | 162 passed |
| Ruff code quality | Passed |
| Incremental audit tests | Passed |
| Pipeline orchestration tests | Passed |

### Run Tests

```bash
python -m pytest -v
```

### Run Ruff

```bash
ruff check .
```

These results reflect the local development test execution, not validation of a live AWS deployment.

## 9. Future Enhancements

The following improvements could extend the project towards a production-ready AWS implementation:

- Deploy the ingestion and validation workflows using AWS Lambda.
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

## 11. License

This project is available under the license specified in the [`LICENSE`](LICENSE) file.

## 12. Project Status

**Local implementation:** Completed

**AWS deployment:** Partially done with no-cost services

| Component | Status |
|---|---|
| Python data quality pipeline | Implemented |
| Incremental batch processing | Implemented |
| Transaction-level audit | Implemented |
| Monitoring and reporting | Implemented locally |
| Automated testing | 162 tests passed |
| Code quality checks | Passed |
| AWS architecture and service designs | Documented |
| Live AWS deployment | Partially Implemented |

This project demonstrates practical data engineering skills in Python, data quality automation, incremental processing, SQL analytics, testing, monitoring and AWS serverless architecture design.

