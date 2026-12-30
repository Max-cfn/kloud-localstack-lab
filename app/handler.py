"""Index metadata from S3 notifications delivered through SQS."""
import json
import os
from urllib.parse import unquote_plus


def records(event):
    for message in event["Records"]:
        notification = json.loads(message["body"])
        # S3 sends a distinct test notification when configuring the destination.
        if notification.get("Event") == "s3:TestEvent":
            continue
        for record in notification["Records"]:
            bucket = record["s3"]["bucket"]["name"]
            obj = record["s3"]["object"]
            key = unquote_plus(obj["key"])
            yield {
                "object_id": {"S": f"{bucket}/{key}"},
                "bucket": {"S": bucket},
                "key": {"S": key},
                "size": {"N": str(obj["size"])},
                "etag": {"S": obj.get("eTag", "")},
            }


def handle(event, context):
    import boto3

    dynamodb = boto3.client("dynamodb")
    count = 0
    for item in records(event):
        dynamodb.put_item(TableName=os.environ["TABLE_NAME"], Item=item)
        count += 1
    return {"indexed": count}
