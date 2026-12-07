# ⚡ Serverless Data Quality Monitoring on AWS

\<p align="center">
&#x20; \<strong>Automated Data Validation | Incremental Processing | Data Observability\</strong>
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.13-3776AB?logo=python\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/AWS-Serverless%20Architecture-FF9900?logo=amazonaws&logoColor=white](https://img.shields.io/badge/AWS-Serverless%20Architecture-FF9900?logo=amazonaws\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Tests-162%20Passed-2EA44F?logo=pytest&logoColor=white](https://img.shields.io/badge/Tests-162%20Passed-2EA44F?logo=pytest\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Code%20Quality-Ruff-6A5ACD](https://img.shields.io/badge/Code%20Quality-Ruff-6A5ACD)" />
&#x20; \<img src="[https://img.shields.io/badge/Execution-Local%20Implementation-lightgrey](https://img.shields.io/badge/Execution-Local%20Implementation-lightgrey)" />
\</p>

---

## 🎯 Executive Summary

Financial transaction data frequently arrives with missing values, duplicate transactions, inconsistent formats and invalid business records. Without automated validation and monitoring, these issues can affect downstream analytics, reporting and business decisions.

This project demonstrates an automated **Data Quality Monitoring Platform** developed using Python and designed around a proposed AWS serverless architecture.

The solution processes an initial dataset and incremental transaction batches through configurable validation rules, data normalisation, duplicate detection, record quarantine, transaction-level auditing and monitoring.

The architecture maps the processing capabilities to Amazon S3, AWS Lambda, AWS Glue Data Catalog, Amazon Athena, Amazon CloudWatch and AWS IAM.

**Implementation status:** The Python pipeline is implemented and tested locally. AWS architecture, service configurations and Lambda handler designs are included, but live AWS infrastructure has not been deployed or verified.

## 📌 Project Highlights

| Capability                    |                           Result |
| ----------------------------- | -------------------------------: |
| Financial transaction records |                        1,000,000 |
| Processing batches            |        1 initial + 6 incremental |
| Accepted records              |                 880,474 (88.05%) |
| Rejected records              |                 119,526 (11.95%) |
| Automated tests               |                       162 passed |
| Code quality                  |               Ruff checks passed |
| Processing approach           | Local event-driven orchestration |
| Cloud architecture            |   Proposed AWS serverless design |

### Business Problem

The objective was to build a reusable data quality framework capable of identifying and isolating unreliable financial transaction records while maintaining processing history across multiple incoming batches.

### Engineering Approach

The solution follows this processing lifecycle:

`INGEST → NORMALISE → VALIDATE → QUARANTINE → AUDIT → MONITOR`

---

## 🏗️ 1. Implemented Pipeline Architecture

The local implementation uses modular Python components to simulate an automated data engineering workflow.

```mermaid
flowchart TD
    A["Initial Transaction Dataset"] --> C["Data Ingestion"]
    B["Incremental Transaction Batches"] --> C

    C --> D["File Detection and Loading"]
    D --> E["Data Normalisation"]
    E --> F["Configurable Data Quality Validation"]

    F --> G{"Validation Result"}

    G -->|"Valid Records"| H["Accepted Data"]
    G -->|"Invalid Records"| I["Rejected / Quarantined Data"]

    H --> J["Incremental Processing and Audit"]
    I --> K["Rejection Reports"]

    J --> L["Quality Reports and Metrics"]
    K --> L

    L --> M["Monitoring and Alert Records"]
```

### Pipeline Components

| Component              | Responsibility                                               |
| ---------------------- | ------------------------------------------------------------ |
| Ingestion              | Loads initial and incremental transaction files              |
| Normalisation          | Standardises configured categorical values                   |
| Validation             | Checks schema, missing values, duplicates and invalid values |
| Processing             | Separates accepted and rejected records                      |
| Incremental management | Tracks file hashes and processing history                    |
| Transaction audit      | Tracks previously accepted transaction IDs                   |
| Monitoring             | Generates execution events, metrics and alerts               |
| Reporting              | Produces batch-level data quality reports                    |

---

## ☁️ 2. Proposed AWS Serverless Architecture

The target architecture maps the locally implemented capabilities to managed AWS services.

```mermaid
flowchart TD
    A["Incoming Transaction Files"] --> B["Amazon S3"]
    B --> C["AWS Lambda - Ingestion Handler"]
    C --> D["AWS Lambda - Validation Handler"]

    D --> E{"Data Quality Result"}

    E -->|"Valid Data"| F["S3 - Accepted Data"]
    E -->|"Rejected Data"| G["S3 - Rejected Data"]

    F --> H["AWS Glue Data Catalog"]
    G --> H

    H --> I["Amazon Athena"]
    I --> J["Quality Analysis and Reporting"]

    C --> K["Amazon CloudWatch"]
    D --> K
    J --> K

    K --> L["Monitoring and Alerting"]

    M["AWS IAM"] -.-> C
    M -.-> D
    M -.-> H
    M -.-> I
```

### AWS Service Responsibilities

| AWS Service           | Intended Responsibility                               |
| --------------------- | ----------------------------------------------------- |
| Amazon S3             | Store incoming, accepted and rejected data            |
| AWS Lambda            | Execute ingestion, validation and alert workflows     |
| AWS Glue Data Catalog | Maintain table and schema metadata                    |
| Amazon Athena         | Query data and analyse quality results                |
| Amazon CloudWatch     | Collect logs, metrics and monitoring information      |
| AWS IAM               | Apply access permissions and least-privilege policies |

**Important:** This is a proposed target architecture. The diagram does not represent a deployed or tested AWS environment.

---

## 📊 3. Project Results

The local pipeline processed one million financial transaction records across an initial dataset and six incremental batches.

### Overall Processing Metrics

| Metric           |   Records | Percentage |
| ---------------- | --------: | ---------: |
| Total records    | 1,000,000 |       100% |
| Accepted records |   880,474 |     88.05% |
| Rejected records |   119,526 |     11.95% |

### Data Quality Distribution

```mermaid
pie showData
    title Financial Transaction Processing Results
    "Accepted Records" : 880474
    "Rejected Records" : 119526
```

Rejected records were intentionally isolated because they failed configured data quality rules. They represent validation outcomes, not pipeline execution failures.

### Batch Processing Results

| Batch     |      Received |    Accepted |    Rejected |
| --------- | ------------: | ----------: | ----------: |
| Initial   |        48,000 |         629 |      47,371 |
| Batch 001 |       100,000 |      91,657 |       8,343 |
| Batch 002 |       100,000 |      92,363 |       7,637 |
| Batch 003 |       150,000 |     138,900 |      11,100 |
| Batch 004 |       200,000 |     185,004 |      14,996 |
| Batch 005 |       200,000 |     184,903 |      15,097 |
| Batch 006 |       202,000 |     187,018 |      14,982 |
| **Total** | **1,000,000** | **880,474** | **119,526** |

### Engineering Validation

- 162 automated tests passed.
- Ruff code quality checks passed.
- Incremental file tracking and idempotency implemented.
- Transaction-level audit and cross-batch duplicate detection implemented.
- Accepted and rejected records stored separately.
- Batch-level data quality reports generated.
- Execution metrics, events and alert records generated locally.

---

## ⚙️ 4. Engineering Capabilities

### 4.1 Event-Driven Incremental Processing

- Automated file detection using a local file-watching mechanism.
- Initial and subsequent batch ingestion.
- Modular processing orchestration.
- Batch-level execution tracking.
- Configurable pipeline behaviour.

### 4.2 Multi-Layer Data Quality Framework

- Configurable validation rules using YAML.
- Required-field and missing-value detection.
- Duplicate transaction identification.
- Schema and column validation.
- Invalid business-value detection.
- Transaction date validation and freshness monitoring.
- Categorical data normalisation.

### 4.3 Intelligent Rejection and Quarantine

- Separate accepted and rejected records.
- Configurable data quality rules.
- Invalid record isolation.
- Rejection reporting and audit information.
- Exact duplicate handling using a keep-first policy.

### 4.4 Incremental Processing and Idempotency

- File hash tracking.
- Initial and incremental batch processing.
- Transaction-level audit tracking.
- Previously processed transaction ID detection.
- Cross-batch duplicate prevention.
- Protection against unnecessary reprocessing.

### 4.5 Monitoring, Audit and Observability

- Batch-level quality reports.
- Processing metrics and execution events.
- Local alert generation.
- Transaction processing audit.
- Quality summaries and reporting.
- Structured application logging.

### 4.6 AWS Serverless Architecture Design

- S3 storage design.
- Lambda handler implementations.
- Glue Data Catalog schema definitions.
- Athena analytical SQL queries.
- CloudWatch monitoring and alarm configurations.
- IAM execution role and access policy designs.

The AWS components are architectural designs and local handler implementations. Live AWS integration has not been deployed or verified.

---

## 🛠️ 5. Technology Stack

### Programming and Data Processing

| Technology  | Purpose                          |
| ----------- | -------------------------------- |
| Python 3.13 | Core application development     |
| Pandas      | Data manipulation and validation |
| PyYAML      | Configurable quality rules       |
| Pytest      | Automated testing                |
| Ruff        | Code quality and linting         |

### Data Engineering

| Technology | Purpose                                    |
| ---------- | ------------------------------------------ |
| CSV        | Transaction data ingestion                 |
| DuckDB     | Local SQL analytics and audit storage      |
| SQL        | Data quality analysis and reporting        |
| SHA-256    | File integrity and change tracking         |
| JSON       | Configuration, audit and execution records |

### AWS Target Architecture

| Service               | Intended Use                   |
| --------------------- | ------------------------------ |
| Amazon S3             | Data storage                   |
| AWS Lambda            | Serverless processing          |
| AWS Glue Data Catalog | Metadata management            |
| Amazon Athena         | Analytical queries             |
| Amazon CloudWatch     | Monitoring and alerting        |
| AWS IAM               | Identity and access management |

### Development and Automation

- Git and GitHub
- GitHub Actions
- YAML configuration
- Windows PowerShell
- Local Python virtual environment

---

## 📂 6. Repository Structure

```text
Serverless-Data-Quality-Monitoring-AWS/
│
├── .github/
│   └── workflows/
│       ├── code-quality.yml
│       └── python-ci.yml
│
├── aws/
│   ├── athena/
│   ├── cloudwatch/
│   ├── glue/
│   ├── iam/
│   ├── lambda/
│   └── s3/
│
├── config/
│   ├── logging_config.yaml
│   ├── pipeline_config.yaml
│   └── quality_rules.yaml
│
├── docs/
│   ├── architecture.md
│   ├── aws_service_mapping.md
│   ├── business_requirements.md
│   ├── cost_analysis.md
│   ├── data_dictionary.md
│   ├── data_quality_framework.md
│   ├── deployment_guide.md
│   ├── event_driven_processing.md
│   ├── incremental_loading.md
│   ├── pipeline_documentation.md
│   ├── project_overview.md
│   ├── security_and_iam.md
│   └── troubleshooting.md
│
├── monitoring/
│   ├── local_monitoring.py
│   └── sample_alerts.json
│
├── sql/
│   ├── athena/
│   └── duckdb/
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
├── tests/
│
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

Generated datasets, local databases and execution reports are excluded from Git to keep the repository lightweight.

---

## 🚀 7. Getting Started

### Prerequisites

- Python 3.13
- Git
- Visual Studio Code or another Python IDE

### Clone the Repository

```bash
git clone https://github.com/sejal-gohil09/Serverless-Data-Quality-Monitoring-AWS.git
```

```bash
cd Serverless-Data-Quality-Monitoring-AWS
```

### Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install --upgrade pip
```

```powershell
pip install -r requirements.txt
```

Install development dependencies:

```powershell
pip install -r requirements-dev.txt
```

### Configuration

Review the configuration files:

- `config/pipeline_config.yaml`
- `config/quality_rules.yaml`
- `config/logging_config.yaml`

Use `.env.example` as a reference for environment configuration. Do not commit actual credentials or secret values.

### Run the Local File-Watching Pipeline

```powershell
python -m src.orchestration.local_runner
```

The local runner watches the configured incremental input directory and processes incoming files. It is a continuous process; use `Ctrl + C` to stop it.

Refer to `docs/deployment_guide.md` for the detailed local execution workflow.

---

## 🧪 8. Testing and Code Quality

### Run Automated Tests

```powershell
python -m pytest -v
```

**Verified test result:** 162 tests passed.

### Run Ruff Checks

```powershell
ruff check .
```

**Verified result:** All Ruff checks passed.

### Continuous Integration

GitHub Actions workflows are included for:

- Python automated testing.
- Code quality validation.

The workflows can be monitored from the repository's **Actions** tab.

---

## 📚 9. Technical Documentation

Detailed project documentation is available in the `docs/` directory.

| Document                                                   | Description                                 |
| ---------------------------------------------------------- | ------------------------------------------- |
| [Architecture](docs/architecture.md)                       | Pipeline architecture and processing design |
| [AWS Service Mapping](docs/aws_service_mapping.md)         | Mapping local components to AWS services    |
| [Business Requirements](docs/business_requirements.md)     | Business problem and solution requirements  |
| [Cost Analysis](docs/cost_analysis.md)                     | AWS cost considerations                     |
| [Data Dictionary](docs/data_dictionary.md)                 | Dataset fields and definitions              |
| [Data Quality Framework](docs/data_quality_framework.md)   | Validation rules and quality controls       |
| [Deployment Guide](docs/deployment_guide.md)               | Local execution and deployment design       |
| [Event-Driven Processing](docs/event_driven_processing.md) | File detection and orchestration            |
| [Incremental Loading](docs/incremental_loading.md)         | Incremental processing and audit strategy   |
| [Pipeline Documentation](docs/pipeline_documentation.md)   | Pipeline components and workflow            |
| [Project Overview](docs/project_overview.md)               | Project objectives and scope                |
| [Security and IAM](docs/security_and_iam.md)               | Security design and access policies         |
| [Troubleshooting](docs/troubleshooting.md)                 | Common issues and resolutions               |

---

## 🔮 10. Future Enhancements

Potential next steps for the platform include:

- Deploy the proposed architecture using AWS infrastructure.
- Configure S3 event notifications to trigger Lambda functions.
- Integrate live AWS Glue Data Catalog metadata.
- Execute quality queries through Amazon Athena.
- Configure CloudWatch dashboards and alarms.
- Introduce automated notification delivery.
- Add infrastructure deployment automation.
- Extend validation to additional transaction datasets.

These are planned enhancements, not currently verified live integrations.

---

## 📌 11. Project Status

| Area                              | Status       |
| --------------------------------- | ------------ |
| Local Python pipeline             | Completed    |
| Data quality validation           | Completed    |
| Incremental processing            | Completed    |
| Transaction-level auditing        | Completed    |
| Local monitoring and reporting    | Completed    |
| Automated tests                   | 162 passed   |
| Ruff code quality                 | Passed       |
| AWS architecture design           | Documented   |
| AWS service configuration designs | Documented   |
| Live AWS deployment               | Not deployed |

**Deployment distinction:** This repository demonstrates a working local data engineering implementation and a proposed AWS serverless target architecture. No live AWS infrastructure or cloud execution has been claimed.

**Cost consideration:** AWS deployment may incur charges. Review the cost analysis and AWS pricing before provisioning any resources. AWS Free Tier eligibility does not guarantee zero cost.

---

## 📄 12. License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

\<p align="center">   \<strong>Built with Python, SQL and AWS serverless architecture design.\</strong> \</p>

\<p align="center">   \<a href="[https://github.com/sejal-gohil09](https://github.com/sejal-gohil09)">GitHub Profile\</a>   \&nbsp; | \&nbsp;   \<a href="[https://github.com/sejal-gohil09/Serverless-Data-Quality-Monitoring-AWS](https://github.com/sejal-gohil09/Serverless-Data-Quality-Monitoring-AWS)">Project Repository\</a> \</p>
