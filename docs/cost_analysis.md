# Cost Analysis

## 1. Purpose

This document describes the expected cost considerations for the Serverless Data Quality Monitoring project.

The current implementation is local-first. Python, DuckDB and the automated test suite run locally, without requiring continuously running AWS infrastructure.

The AWS architecture is a proposed design and has not been deployed.

## 2. Local Development Costs

| Component | Technology | Cost consideration |
|---|---|---|
| Data processing | Python and pandas | Open-source software |
| Analytical storage | DuckDB | Open-source database |
| Automated testing | pytest | Open-source testing framework |
| Code quality | Ruff | Open-source code quality tool |
| Data storage | Local CSV files | Uses local disk space |
| Monitoring | Local Python modules | No AWS monitoring charges |

Local development avoids AWS service usage charges, although computer, electricity and disk-storage costs still apply.

## 3. Proposed AWS Cost Considerations

| AWS service | Intended use | Potential cost driver |
|---|---|---|
| Amazon S3 | Store raw, valid and rejected files | Storage volume, requests and data transfer |
| AWS Lambda | Execute ingestion and validation | Invocations and execution duration |
| AWS Glue Data Catalog | Maintain table metadata | Applicable catalog usage and requests |
| Amazon Athena | Query transaction datasets | Amount of data scanned |
| Amazon CloudWatch | Logs, metrics and alarms | Log ingestion, storage, metrics and alarms |
| AWS IAM | Manage access permissions | IAM itself has no additional charge for standard use |

Actual charges depend on AWS region, configuration, usage and current pricing.

## 4. Cost-Control Strategy

The proposed deployment should use the following cost-control measures:

- Keep development and testing local wherever practical.
- Use small sample datasets when testing cloud integration.
- Configure S3 lifecycle policies where appropriate.
- Avoid unnecessary Lambda invocations.
- Use efficient file formats and partitioning for analytical queries.
- Limit Athena queries to the required data.
- Monitor CloudWatch log retention and metric usage.
- Remove unused test resources after experiments.
- Set AWS Budgets and billing alerts before enabling paid services.

## 5. Free Tier Considerations

AWS Free Tier eligibility and allowances depend on the account, service, region and current AWS terms.

Free Tier usage must not be treated as a guarantee of zero cost.

Before deploying any component:

1. Review the current AWS pricing page.
2. Confirm account-specific Free Tier eligibility.
3. Estimate expected storage, requests and execution usage.
4. Configure billing alerts and budgets.
5. Verify whether the proposed service or feature has additional charges.

## 6. Current Project Cost Status

| Area | Current status |
|---|---|
| Local Python pipeline | Implemented locally |
| DuckDB analytics | Implemented locally |
| Local monitoring | Implemented locally |
| AWS infrastructure | Not deployed |
| AWS service charges for this implementation | No live AWS usage is claimed |
| Future cloud deployment costs | Not yet estimated |

## 7. Conclusion

The project uses a local-first development approach to demonstrate data engineering and data quality capabilities while avoiding unnecessary cloud expenditure.

The proposed AWS architecture provides a path towards serverless deployment. Any future deployment should be cost-estimated and approved before resources are created.

**Important:** AWS Free Tier does not guarantee that