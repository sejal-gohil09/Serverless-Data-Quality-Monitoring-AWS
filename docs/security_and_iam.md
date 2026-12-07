# Security and IAM Design

## 1. Overview

Security is an important consideration when processing financial transaction data.

This document describes the security principles and AWS Identity and Access Management (IAM) design proposed for the Serverless Data Quality Monitoring architecture.

The current implementation runs locally. The AWS security configuration is documented as a target design and has not been deployed or security-tested in a live AWS environment.

## 2. Security Objectives

The proposed security design aims to:

- Restrict access to authorised services and users.
- Protect raw, processed and rejected transaction data.
- Apply least-privilege permissions.
- Avoid exposing credentials in source code.
- Maintain appropriate execution logs.
- Support controlled access to analytical resources.

## 3. IAM Security Principles

The architecture follows these principles:

### Least Privilege

Each AWS service should receive only the permissions required to perform its assigned task.

### Role-Based Access

AWS services should use IAM roles rather than hardcoded access keys.

### Separation of Responsibilities

Ingestion, validation and monitoring components should have clearly defined responsibilities and appropriate permissions.

### Credential Protection

Credentials and sensitive configuration must not be committed to GitHub.

### Controlled Resource Access

Permissions should be restricted to the required S3 buckets, prefixes and other AWS resources.

## 4. Proposed IAM Role Design

| IAM role | Intended responsibility |
|---|---|
| Lambda ingestion execution role | Read incoming files and initiate ingestion processing |
| Lambda validation execution role | Read input data and write valid and rejected outputs |
| Monitoring execution permissions | Publish required monitoring information |
| Developer access role or user | Perform authorised development and deployment tasks |

Each role should be reviewed individually before deployment.

## 5. Proposed Permission Mapping

| Component | Required access |
|---|---|
| Ingestion Lambda | Read approved raw-data S3 objects |
| Validation Lambda | Read input data and write approved output prefixes |
| Glue Data Catalog | Create or update required metadata |
| Athena | Execute approved queries and access required query results |
| CloudWatch | Write execution logs and publish required metrics |
| Developer | Manage only approved development resources |

Permissions should be restricted to specific resource ARNs wherever possible.

## 6. S3 Data Protection

The proposed S3 design should include:

- Private buckets with public access blocked.
- Appropriate bucket policies.
- Restricted access to raw, processed and rejected prefixes.
- Encryption at rest.
- Secure transport using HTTPS.
- Lifecycle and retention policies.
- Versioning where recovery requirements justify it.

## 7. Lambda Security

Lambda functions should:

- Use dedicated execution roles where appropriate.
- Validate incoming event information.
- Avoid logging sensitive transaction values unnecessarily.
- Use environment variables or an appropriate secrets-management service for sensitive configuration.
- Apply suitable timeout and memory settings.
- Handle errors without exposing credentials or sensitive information.

## 8. Logging and Monitoring Security

CloudWatch is the proposed monitoring service.

Security considerations include:

- Restricting access to log groups.
- Avoiding unnecessary sensitive data in logs.
- Defining suitable log retention periods.
- Monitoring failed executions.
- Reviewing unexpected access patterns.
- Protecting monitoring configuration from unauthorised changes.

## 9. Secrets and Configuration Management

The project includes `.env.example` as a reference for local configuration.

The following rules apply:

- Never commit real credentials.
- Keep `.env` files out of source control.
- Use IAM roles for AWS service authentication.
- Use AWS Secrets Manager or Systems Manager Parameter Store when deployment requires protected secrets.
- Rotate credentials where applicable.

## 10. Security Validation Checklist

| Security control | Target status |
|---|---|
| Least-privilege IAM policies | Designed |
| Private S3 bucket access | Proposed |
| S3 encryption | Proposed |
| HTTPS data transfer | Proposed |
| Lambda execution roles | Designed |
| Credential protection | Local configuration approach documented |
| CloudWatch log access restrictions | Proposed |
| Live AWS security testing | Not performed |

## 11. Limitations

- AWS IAM policies have not been deployed or tested against live resources.
- Live S3 bucket security settings have not been verified.
- AWS encryption configuration has not been deployed.
- Production security review has not been performed.
- Compliance with financial-sector regulatory requirements is not claimed.

## 12. Conclusion

The proposed security architecture applies AWS IAM, least-privilege permissions, controlled S3 access, secure configuration and monitoring principles.

These controls provide a foundation for a future AWS deployment. They must be implemented and verified before the solution is used with real financial data.