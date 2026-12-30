# Experiment protocol (draft)

## Research question

Can the same IaC and application code run against a local AWS emulator and real AWS with comparable functional behavior? What remains outside local testing?

Two independent Terraform states use the same module. The local root uses fixed loopback endpoints and dummy credentials; AWS uses an explicit account allowlist and real short-lived credentials. The Lambda handler is identical. Tests use synthetic text files, never company/customer data.

## Test matrix

| Check | LocalStack | AWS | Evidence |
| --- | --- | --- | --- |
| terraform init / validate / plan / apply | Not run | Not run | CLI logs and exit code |
| S3 upload and SHA-256 roundtrip | Not run | Not run | Integration report |
| S3 notification → SQS → Lambda → DynamoDB index | Not run | Not run | Integration report and logs |
| SQS malformed message / retry → DLQ | Planned | Planned | DLQ and worker logs |
| IAM denial with restricted identity | Planned | Planned | Explicit API denial, not policy presence alone |
| Terraform no-op plan | Planned | Planned | plan exit code |
| Cleanup verification | Planned | Planned | empty resource lists for this project |

The handler parser is unit-tested separately. A unit-test pass is not equivalent to an integration pass.

Run equal number of 1-object sequential trials on each target, same synthetic payload length and AWS region. Record cold and warm runs separately; report counts, failures, median and range. Polling cadence (500 ms), internet RTT and SDK retries are part of observed time. Report deployment and provisioning times separately including/excluding initial downloads. Never infer production throughput or AWS SLA from this lab.

## Sovereignty assessment

Rather than inventing a sovereignty score, record verifiable gates:

1. **Data residency**: inspect synthetic S3 payload, DynamoDB state, Terraform state, logs and backup locations. Local delivery is not proof of no data egress.
2. **Runtime dependence**: capture actual outbound connections during license activation, image pulls, dependency downloads, test execution and shutdown. Test warm start with a controlled isolated test network only on a dedicated host; do not modify company network or security controls. A two-minute offline test is insufficient to evaluate license renewal.
3. **Ownership and control**: who controls host, encryption, access, audit logs, registry, build runners, telemetry and deletion?
4. **Licensing**: document eligibility, commercial-use costs and renewal requirements for the tested LocalStack edition. Evaluate Enterprise offline image separately; do not claim Hobby offers equivalent isolation.
5. **Portability**: compare changed Terraform provider settings vs shared resources, and count operations that require real AWS. Emulation is not the ability to self-host AWS production services.

Mark each gate as confirmed, conditional, failed, or not tested with underlying evidence. Compare local workstation, managed AWS region and potential enterprise offline deployment; the latter remains hypothetical until tested. No legal compliance or SecNumCloud certification conclusion can be derived from this demo.

## Screenshot evidence

Capture real terminal output from actual executions, and optionally the AWS console resource pages in the approved sandbox. Crop account IDs, ARNs, credentials, corporate/client names, browser profile/avatar, other tabs and irrelevant desktop content. Keep screenshots labeled with target, operation, version and date. Record raw JSON and sanitized logs alongside captures. Never fabricate a terminal, cloud console, or timing result.
