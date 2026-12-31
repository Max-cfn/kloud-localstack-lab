# Evidence status

- Python unit tests: 3 passed on the local workstation.
- Terraform static validation: AWS configuration passed `terraform validate` with Terraform 1.11.4 in CloudShell. In addition, the [GitHub Actions run for commit `79787a8`](https://github.com/Max-cfn/kloud-localstack-lab/actions/runs/52875708549) completed successfully: both Terraform roots passed `init -backend=false` and `validate`, and the Python unit-test job passed. No plan, apply or integration test was performed by this CI workflow.
- LocalStack startup: verified on Docker Desktop with image `localstack/localstack:2026.12` (reported version 2026.12.2); licence activated, health endpoint responded and the container reached `healthy` after fixing the health check. This does not constitute an integration test.
- LocalStack integration: pending Terraform deployment and the synthetic end-to-end test.
- AWS integration: an initial deployment in `eu-west-3` was interrupted when CloudShell storage filled during provider installation. The local Terraform state was truncated, so the end-to-end test was not run. The lab's S3 bucket, SQS queues, Lambda and event mapping, DynamoDB table, log group and IAM role were removed with targeted AWS API calls; subsequent checks confirmed they were absent. This is not a successful integration test.
- Screenshots: four cropped captures from the LocalStack Resource Browser are available below. End-to-end evidence is still pending.
- No deployment measurements, timings or cost figures have been claimed.

## Manual service checks — 30–31 December 2026

These are standalone checks on LocalStack 2026.12.2, Hobby, in `us-east-1`, with the synthetic account `000000000000`. They were performed through the Resource Browser, without Terraform or AWS calls.

| Check | Observation | Evidence |
| --- | --- | --- |
| SQS, 30 December | Created `kloud-lab-local-demo`, sent a synthetic JSON message and observed one message in the queue. Deleted the queue afterwards and verified it was no longer listed. | [Queue](screenshots/localstack-sqs-queue.jpg), [message](screenshots/localstack-sqs-message.jpg) |
| DynamoDB, 31 December | Created `kloud-lab-local-ddb-demo` (`object_key` string partition key, on-demand billing), inserted one synthetic item and observed it in the items list. Deleted the table and verified it was no longer listed. | [Item](screenshots/localstack-dynamodb-item.jpg) |
| S3, 30–31 December | Bucket listing returned a signature mismatch in the Resource Browser on both days, even though the service was reported as running. `S3_VALIDATE_SIGNATURES=1` is configured; the cause remains unconfirmed. An empty table following this error is not proof of an empty bucket list. | [Signature error](screenshots/localstack-s3-signature-error.jpg) |

The SQS message was `{"source":"kloud-lab","event":"test-local","message":"Bonjour LocalStack"}`. The DynamoDB record was `{"object_key":"demo.txt","size_bytes":17,"source":"kloud-lab","event":"manual-test"}`; its size is fictitious, not an observed file size. The screenshots are recropped to exclude the personal account sidebar; they show only synthetic data and a loopback endpoint.

The next diagnostic is a signed `ListBuckets` request from an independent SDK using the same dummy credentials and endpoint as the Terraform provider. The Resource Browser's authentication context differs from that provider's configuration; whether this explains the signature failure remains a hypothesis, not a confirmed cause. The independent request and object roundtrip have not been executed. Keep signature validation enabled; neither the full S3-to-SQS-to-Lambda-to-DynamoDB pipeline nor real AWS parity has been demonstrated.

### Independent S3 diagnostic (planned, not executed)

After starting LocalStack with the documented configuration, install the lab's Python requirements and run this read-only request from the repository root. It addresses only the loopback emulator and does not use real AWS credentials or Terraform state.

```python
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

s3 = boto3.client(
    "s3",
    endpoint_url="http://127.0.0.1:4566",
    region_name="us-east-1",
    aws_access_key_id="test",
    aws_secret_access_key="test",
    config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
)
try:
    response = s3.list_buckets()
    print("ListBuckets status:", response["ResponseMetadata"]["HTTPStatusCode"])
except ClientError as error:
    print("ListBuckets error:", error.response["Error"]["Code"])
    raise SystemExit(1)
```

Record the LocalStack version, client version, region, HTTP status and S3 error code without logging authorization headers. A successful response supports an interface-specific difference but does not establish its exact cause or demonstrate object operations. A signature error from both clients requires investigation of the signing configuration before proceeding; a connection error does not test signing at all.

Only after a successful listing, create a new uniquely named synthetic bucket, upload and download a generated object, compare SHA-256 hashes, delete that object and bucket, and verify removal. Never modify pre-existing buckets. Record these results separately from the Terraform-managed end-to-end integration. All of these steps remain pending.
