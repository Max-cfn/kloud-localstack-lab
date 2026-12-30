# Kloud Lab — LocalStack vs AWS

Reproducible experiments for a Kloud.blog article: how far can we test an AWS infrastructure locally?

The lab deploys one shared Terraform module to two strictly separate environments:

```mermaid
flowchart LR
  A[Upload synthetic file] --> B[S3 bucket]
  B --> C[SQS queue]
  C --> D[Lambda worker]
  D --> E[DynamoDB metadata]
  C -. retries exhausted .-> F[Dead-letter queue]
```

LocalStack emulates these AWS APIs; it is not evidence that production AWS behaves identically. Results, licensing and data-residency limitations are tracked in `docs/`. No AWS services should be deployed without an explicitly approved sandbox account.

## Prerequisites

- Docker Engine + Compose v2 (Linux containers)
- Terraform >= 1.6
- Python 3.11+ with boto3 for integration tests
- A valid LocalStack developer token (Hobby is for non-commercial experimentation only)
- Optional: an AWS sandbox with temporary credentials and an approved budget

The maintained LocalStack release requires authentication. Do not commit credentials; use environment variables, a private `.env` or the secret manager of your CI platform.

## Repository layout

- `infra/modules/ingest/` — shared IaC
- `infra/local/` and `infra/aws/` — isolated providers and state
- `app/` — Lambda source
- `tests/` — unit and integration checks
- `docs/` — methodology, article draft, evidence log

The first rule of this lab is to distinguish measured facts from documentation and assumptions.
