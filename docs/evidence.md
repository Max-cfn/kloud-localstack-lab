# Evidence status

- Python unit tests: 3 passed on the local workstation.
- Terraform static validation: AWS configuration passed `terraform validate` with Terraform 1.11.4 in CloudShell. Local configuration validation was interrupted and remains pending.
- LocalStack startup: verified on Docker Desktop with image `localstack/localstack:2026.12` (reported version 2026.12.2); licence activated, health endpoint responded and the container reached `healthy` after fixing the health check. This does not constitute an integration test.
- LocalStack integration: pending Terraform deployment and the synthetic end-to-end test.
- AWS integration: an initial deployment in `eu-west-3` was interrupted when CloudShell storage filled during provider installation. The local Terraform state was truncated, so the end-to-end test was not run. The lab's S3 bucket, SQS queues, Lambda and event mapping, DynamoDB table, log group and IAM role were removed with targeted AWS API calls; subsequent checks confirmed they were absent. This is not a successful integration test.
- Screenshots: pending real integration runs.
- No deployment measurements, timings or cost figures have been claimed.
