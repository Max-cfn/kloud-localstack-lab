# Evidence status

- Python unit tests: 3 passed on the local workstation.
- Terraform static validation: AWS configuration passed `terraform validate` with Terraform 1.11.4 in CloudShell. Local configuration validation was interrupted and remains pending.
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

The next diagnostic is a signed `ListBuckets` request from an independent SDK or CLI, targeting only the local endpoint with dummy credentials, followed by a synthetic object roundtrip if the request succeeds. Do not disable signature validation to obtain a passing result. The host command session could not access the Docker API or reach port 4566; this check was not executed. Neither the full S3-to-SQS-to-Lambda-to-DynamoDB pipeline nor real AWS parity has been demonstrated.
