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

The previous AWS attempt was interrupted by storage exhaustion and left a truncated Terraform state. The resources created by that attempt were removed and their absence verified; the state must never be reused. A new deployment requires explicit approval and a clean, independent AWS working directory/state.

Before starting a new attempt:

- Approve the sandbox account, region, budget and cleanup window; authenticate using short-lived credentials and verify the account with STS.
- Ensure sufficient free disk space for Terraform providers, plans, runtime files and state, or use a properly provisioned dedicated runner. A successful `init` alone does not establish that enough capacity remains for an apply.
- Configure a fresh state location, preferably an approved durable backend with access control, encryption and locking; keep it separate from LocalStack and from the failed attempt. Never copy or restore the truncated state into it.
- Use a new globally unique lab ID, review a saved plan, and retain an inventory of resources created for targeted cleanup if state is lost. Verify cleanup independently with AWS service APIs.

The following commands are for an explicitly approved manual sandbox run only. Replace the placeholders; never put real credentials or client data in the experiment.

```sh
terraform -chdir=infra/aws init
terraform -chdir=infra/aws validate
terraform -chdir=infra/aws plan -out=lab.tfplan -var lab_id=unique-sandbox-id -var allowed_account_id=YOUR_SANDBOX_ACCOUNT_ID
terraform -chdir=infra/aws show lab.tfplan
# Apply only after reviewing the plan and confirming approval.
terraform -chdir=infra/aws apply lab.tfplan
python tests/integration.py --target aws --approved-account YOUR_SANDBOX_ACCOUNT_ID --runs 10 --output evidence/private/aws.json
terraform -chdir=infra/aws destroy -var lab_id=unique-sandbox-id -var allowed_account_id=YOUR_SANDBOX_ACCOUNT_ID
```

The account allowlist is a guardrail, not a budget cap. A globally unique S3 bucket ID is required. Review the plan before applying and verify deletion afterwards. Resources are disposable: the bucket uses force_destroy so only use generated dummy files. No NAT Gateway or always-running compute is included.

Check [the experiment protocol](docs/methodology.md) and [the article draft](docs/article-fr.md).
