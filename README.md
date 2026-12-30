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

## Run the experiment

From the repository root, copy `.env.example` to `.env` and set your LocalStack developer token and a maintained image tag. The example uses the December 2026 release; verify the exact tag/digest before collecting measurements.

```sh
docker compose pull
docker compose up -d --wait
terraform -chdir=infra/local init
terraform -chdir=infra/local validate
terraform -chdir=infra/local apply -var lab_id=local-demo01
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python tests/integration.py --target local --runs 10 --output evidence/private/local.json
terraform -chdir=infra/local destroy -var lab_id=local-demo01
docker compose down
```

LocalStack's Docker socket mount is privileged in practice; use a dedicated Docker environment with only synthetic data. Keep the emulator bound to loopback. The image pull, provider downloads, Lambda runtime images and licensing activation may need connectivity.

### AWS sandbox (optional)

Authenticate using an approved short-lived AWS CLI profile or an authorized sandbox CloudShell session. Confirm account identity using STS; replace the placeholders below. Do not copy real data or credentials into the experiment.

```sh
terraform -chdir=infra/aws init
terraform -chdir=infra/aws validate
terraform -chdir=infra/aws apply -var lab_id=unique-sandbox-id -var allowed_account_id=YOUR_SANDBOX_ACCOUNT_ID
python tests/integration.py --target aws --approved-account YOUR_SANDBOX_ACCOUNT_ID --runs 10 --output evidence/private/aws.json
terraform -chdir=infra/aws destroy -var lab_id=unique-sandbox-id -var allowed_account_id=YOUR_SANDBOX_ACCOUNT_ID
```

The account allowlist is a guardrail, not a budget cap. A globally unique S3 bucket ID is required. Review the plan before applying and verify deletion afterwards. Resources are disposable: the bucket uses force_destroy so only use generated dummy files. No NAT Gateway or always-running compute is included.

Check [the experiment protocol](docs/methodology.md) and [the article draft](docs/article-fr.md).
