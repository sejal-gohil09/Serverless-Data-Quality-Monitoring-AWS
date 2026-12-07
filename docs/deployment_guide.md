# Deployment Guide

## 1. Overview

This guide explains how to set up, configure, test and execute the Serverless Data Quality Monitoring project locally.

The current implementation is designed for local execution. AWS infrastructure deployment is not enabled or verified.

## 2. Prerequisites

Install the following:

| Requirement | Purpose |
|---|---|
| Python 3.10 or later | Run the processing pipeline |
| pip | Install Python dependencies |
| Git | Version control |
| Visual Studio Code | Development environment |
| PowerShell or terminal | Execute commands |

The project has been developed and tested using Python 3.13.2.

## 3. Project Setup

Clone the repository after it has been published to GitHub:

```powershell
git clone <repository-url>
cd "Serverless Data Quality Monitoring AWS"
```

Alternatively, open the existing local project directory.

## 4. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the appropriate execution policy for your environment or run the virtual environment's Python executable directly.

## 5. Install Dependencies

Install runtime dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

## 6. Configuration

Review the project configuration files:

| File | Purpose |
|---|---|
| `config/pipeline_config.yaml` | Pipeline configuration |
| `config/quality_rules.yaml` | Data quality validation rules |
| `config/logging_config.yaml` | Logging configuration |
| `.env.example` | Example environment variables |

If environment variables are required, create a local `.env` file using `.env.example` as a reference.

Do not commit real credentials or sensitive configuration to Git.

## 7. Run the Pipeline

Use the project's orchestration entry point:

```powershell
python -m src.orchestration.local_runner
```

The command should be executed from the project root.

Review the actual command-line options in the script if a specific batch or execution mode is required.

## 8. Run Automated Tests

Execute the complete test suite:

```powershell
python -m pytest -v
```

The recorded project test result is 162 passing tests.

## 9. Run Code Quality Checks

Execute Ruff:

```powershell
python -m ruff check src aws tests
```

The recorded code quality check completed successfully.

## 10. Review Outputs

After execution, inspect the relevant project directories:

| Directory | Contents |
|---|---|
| `data/processed/` | Validated transaction outputs |
| `data/rejected/` | Rejected transaction records |
| `reports/data_quality/` | Data quality reports |
| `reports/execution_logs/` | Pipeline events, metrics and audit information |

Actual output files depend on the selected execution mode and processing batch.

## 11. AWS Deployment Considerations

The repository contains AWS service designs, Lambda handler code, IAM policy examples and monitoring configurations.

Before any live deployment:

1. Review the AWS architecture and service mapping.
2. Confirm the AWS account, region and service pricing.
3. Review IAM policies and permissions.
4. Configure the required S3 bucket and event notifications.
5. Package and configure Lambda functions.
6. Configure Glue Data Catalog and Athena.
7. Set up CloudWatch logging, metrics and alarms.
8. Test with a small sample dataset.
9. Verify security, operational behaviour and costs.

**No live AWS deployment is claimed by this project.** Do not assume that the AWS resources are created simply because their design files exist in the repository.

## 12. Troubleshooting

For common setup and processing problems, refer to `docs/troubleshooting.md`.

## 13. Deployment Status

| Environment | Status |
|---|---|
| Local Python environment | Implemented and tested |
| Local data processing | Implemented and tested |
| Automated testing | 162 tests passing |
| Ruff code quality checks | Passed |
| AWS deployment | Not deployed |

## 14. Conclusion

The project can be installed, executed and tested locally without deploying AWS infrastructure.

The AWS architecture provides a documented path towards a future serverless deployment, subject to implementation, testing and cost approval.