# Data Dictionary

## 1. Purpose

This document describes the fields in the financial transaction dataset used by the Serverless Data Quality Monitoring project.

The source is a CSV-based financial transaction dataset containing deliberately introduced data quality issues.

## 2. Source Dataset

**File:** `Financial_Transactions_Dirty.csv`

**Format:** CSV

**Total fields:** 9

## 3. Column Definitions

| Column | Pandas Data Type | Description |
|---|---|---|
| transaction_id | int64 | Unique identifier assigned to a transaction |
| transaction_date | object | Date on which the transaction occurred |
| customer_id | float64 | Identifier associated with the customer |
| account_type | object | Type of customer account |
| transaction_type | object | Financial transaction category, such as Credit or Debit |
| amount | float64 | Monetary transaction amount |
| currency | object | Currency code associated with the transaction |
| merchant | object | Merchant or business associated with the transaction |
| transaction_status | object | Current status of the transaction |

**Note:** These are the data types inferred by Pandas when reading the source CSV. They are not necessarily the final logical types used after processing.

## 4. Data Quality Considerations

The source dataset contains intentionally introduced data quality issues, including:

| Field | Potential Issue |
|---|---|
| transaction_id | Duplicate identifiers |
| transaction_date | Missing or invalid dates |
| customer_id | Missing customer identifiers |
| account_type | Inconsistent values and abbreviations |
| transaction_type | Invalid or inconsistent categories |
| amount | Negative or invalid monetary values |
| currency | Missing or invalid currency codes |
| merchant | Missing merchant values |
| transaction_status | Unknown or inconsistent statuses |

## 5. Validation and Processing

The local pipeline applies configurable data quality checks, including:

- Missing-value validation.
- Duplicate transaction detection.
- Invalid-value checks.
- Schema validation.
- Value normalisation.
- Valid and rejected record separation.
- Incremental transaction auditing.

## 6. Output Data

Processed records are written to the `data/processed/` directory.

Rejected records are written to the `data/rejected/` directory.

Quality reports are generated under `reports/data_quality/`.

## 7. Important Notes

- The listed Pandas data types describe the source CSV, not a guaranteed database schema.
- Transaction dates require parsing and validation before analytical use.
- Negative transaction amounts are not automatically assumed to be invalid business transactions; their treatment depends on the configured validation rules.
- The exact validation rules are maintained in `config/quality_rules.yaml`.