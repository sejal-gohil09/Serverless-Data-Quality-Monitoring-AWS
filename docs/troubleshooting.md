# Troubleshooting Guide

## 1. Overview

This guide covers common issues that may occur when installing, running, testing and maintaining the Serverless Data Quality Monitoring project.

It focuses on the current local Python implementation. AWS troubleshooting scenarios are included as guidance for future deployment.

## 2. Python Environment Issues

### Problem: Python command not recognised

**Possible cause:** Python is not installed or is not available in the system PATH.

**Resolution:**

```powershell
python --version
```

If the command fails, verify the Python installation and PATH configuration.

### Problem: Virtual environment activation fails

**Possible cause:** PowerShell execution policy restrictions.

**Resolution:**

Check the environment exists:

```powershell
Test-Path .\.venv\Scripts\Activate.ps1
```

If activation is unavailable, run the virtual environment's Python executable directly:

```powershell
.\.venv\Scripts\python.exe --version
```

## 3. Dependency Installation Issues

### Problem: ModuleNotFoundError

**Possible cause:** Required Python dependencies are not installed in the active environment.

**Resolution:**

```powershell
python -m pip install -r requirements.txt
```

For development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

## 4. Data Ingestion Issues

### Problem: Input file not found

**Possible causes:**
- Incorrect working directory.
- Incorrect file path.
- Missing input file.

**Resolution:**

Check the current directory:

```powershell
Get-Location
```

Check the input directory:

```powershell
Get-ChildItem data/raw -Recurse
```

Run the pipeline from the project root and verify the configured input paths.

### Problem: CSV parsing error

**Possible causes:**
- Unexpected delimiters.
- Incorrect encoding.
- Malformed CSV rows.
- Inconsistent column structure.

**Resolution:**

Inspect the source file and confirm its delimiter, encoding and column structure.

## 5. Data Quality Issues

### Problem: Unexpectedly high rejection count

**Possible causes:**
- Incorrect validation rules.
- Unexpected source values.
- Missing required fields.
- Incorrect date or amount formats.

**Resolution:**

1. Review the relevant batch quality report.
2. Inspect the rejected records.
3. Review `config/quality_rules.yaml`.
4. Check the relevant validation module.
5. Confirm that normalisation rules match the intended business rules.

### Problem: Duplicate transaction records

**Possible causes:**
- Repeated transaction IDs within a batch.
- Previously accepted IDs appearing in later batches.

**Resolution:**

Review the transaction audit file:

```text
reports/execution_logs/processed_transaction_ids.json
```

Check the duplicate validation logic and confirm the expected duplicate-handling behaviour.

## 6. Incremental Processing Issues

### Problem: Previously processed file is detected again

**Possible causes:**
- The same file has been submitted again.
- File tracking information is missing.
- File content or hash tracking has changed.

**Resolution:**

Review the file-level audit implementation and associated execution logs.

### Problem: Previously accepted transaction ID is rejected

**Explanation:**

This is expected when a later batch contains a transaction ID that was already accepted in an earlier batch.

The project preserves the earlier accepted record and rejects the newly arriving duplicate.

Do not remove audit entries simply to force duplicate records through validation.

## 7. DuckDB and SQL Issues

### Problem: DuckDB database cannot be accessed

**Possible causes:**
- Incorrect database path.
- Another process is accessing the database.
- Database file is unavailable.

**Resolution:**

Verify the database location and check whether another process is using it.

### Problem: SQL query returns unexpected results

**Resolution:**

1. Confirm the correct database is being queried.
2. Verify that the required pipeline stages completed.
3. Check table schemas and record counts.
4. Review the SQL scripts under `sql/`.

## 8. Testing Issues

### Problem: pytest reports failed tests

Run the full test suite:

```powershell
python -m pytest -v
```

For a specific test file:

```powershell
python -m pytest tests/test_transaction_audit.py -v
```

Review the failure message and traceback.

### Problem: Ruff reports code quality issues

Run:

```powershell
python -m ruff check src aws tests
```

Review the reported file, line number and suggested correction before changing the code.

## 9. Monitoring and Reporting Issues

### Problem: Expected report is missing

**Possible causes:**
- Pipeline execution did not complete.
- Report generation was skipped.
- Output directory is incorrect.

**Resolution:**

Review pipeline events and metrics under:

```text
reports/execution_logs/
```

Also inspect:

```text
reports/data_quality/
```

## 10. Future AWS Troubleshooting

The following are potential issues for a future AWS deployment.

| Issue | Investigation |
|---|---|
| S3 event does not invoke Lambda | Review bucket notification configuration and Lambda invocation permissions |
| Lambda execution fails | Review CloudWatch Logs and function configuration |
| Access denied | Review IAM policies and resource permissions |
| Athena query fails | Check Glue metadata, S3 locations and query permissions |
| Data missing from catalog | Review Glue database and table definitions |
| CloudWatch alarm does not trigger | Check metric configuration, thresholds and alarm state |

These are troubleshooting recommendations, not evidence of live AWS deployment.

## 11. Recommended Debugging Process

When an issue occurs:

1. Reproduce the problem using the smallest suitable input.
2. Identify the affected pipeline stage.
3. Inspect relevant logs and reports.
4. Review the configuration and validation rules.
5. Check the relevant source code and tests.
6. Apply a controlled correction.
7. Rerun the affected tests.
8. Run the complete test suite when appropriate.

## 12. Conclusion

This guide provides a consistent approach to investigating environment, ingestion, validation, incremental processing, SQL, testing and monitoring issues.

Maintaining clear logs, audit records and automated tests helps make the pipeline easier to debug and maintain.