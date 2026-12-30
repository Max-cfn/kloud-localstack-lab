"""Run an identical synthetic integration test against either environment."""
import argparse
import hashlib
import json
import os
import statistics
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=["local", "aws"], required=True)
    parser.add_argument("--approved-account")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--timeout", type=float, default=90)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.runs < 1 or args.timeout <= 0:
        parser.error("--runs and --timeout must be positive")
    import boto3
    from botocore.config import Config

    root = Path(__file__).resolve().parents[1]
    command = ["terraform", f"-chdir={root / 'infra' / args.target}", "output", "-json"]
    output = json.loads(subprocess.check_output(command, text=True))
    values = {key: obj["value"] for key, obj in output.items()}
    region = values["region"]
    if args.target == "local":
        session = boto3.Session(aws_access_key_id="test", aws_secret_access_key="test", region_name=region)
        kwargs = {"endpoint_url": "http://127.0.0.1:4566"}
    else:
        if not args.approved_account or not args.approved_account.isdigit() or len(args.approved_account) != 12:
            parser.error("AWS target requires --approved-account with the sandbox account ID")
        if any(key.startswith("AWS_ENDPOINT_URL") for key in os.environ):
            parser.error("Unset AWS_ENDPOINT_URL variables for the AWS target")
        session = boto3.Session(region_name=region)
        kwargs = {}
        if session.client("sts").get_caller_identity()["Account"] != args.approved_account:
            parser.error("Current AWS account does not match approved sandbox")
    s3 = session.client("s3", config=Config(s3={"addressing_style": "path"}), **kwargs)
    ddb = session.client("dynamodb", **kwargs)
    durations = []
    results = []
    payload = b"Kloud.blog synthetic test file. No customer data."
    for index in range(args.runs):
        key = f"incoming/{uuid.uuid4()}.txt"
        started = time.monotonic()
        result = {"run": index + 1}
        try:
            s3.put_object(Bucket=values["bucket"], Key=key, Body=payload)
            returned = s3.get_object(Bucket=values["bucket"], Key=key)["Body"].read()
            if hashlib.sha256(returned).digest() != hashlib.sha256(payload).digest():
                raise RuntimeError("S3 roundtrip hash mismatch")
            result["s3_roundtrip_ms"] = round((time.monotonic() - started) * 1000, 1)
            item = None
            while time.monotonic() - started < args.timeout:
                response = ddb.get_item(
                    TableName=values["table"],
                    Key={"object_id": {"S": f'{values["bucket"]}/{key}'}},
                    ConsistentRead=True,
                )
                item = response.get("Item")
                if item:
                    break
                time.sleep(0.5)
            if not item or item["size"]["N"] != str(len(payload)) or item["key"]["S"] != key:
                raise RuntimeError("Metadata missing or wrong")
            elapsed = round((time.monotonic() - started) * 1000, 1)
            result.update(status="pass", end_to_end_ms=elapsed)
            durations.append(elapsed)
        except Exception as exc:
            result.update(status="fail", error_type=type(exc).__name__)
        finally:
            results.append(result)
            print(json.dumps(result), flush=True)
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "target": args.target, "region": region,
        "payload_bytes": len(payload), "poll_interval_ms": 500,
        "passed": len(durations), "requested": args.runs,
        "median_end_to_end_ms": statistics.median(durations) if durations else None,
        "runs": results,
    }
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if len(durations) == args.runs else 1


if __name__ == "__main__":
    raise SystemExit(main())
