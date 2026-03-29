import json
import uuid
import os
import boto3
from datetime import datetime, timezone

s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("DroneInspections")
BUCKET_NAME = os.environ["IMAGE_BUCKET_NAME"]


def lambda_handler(event, context):
    try:
        path_params = event.get("pathParameters") or {}
        inspection_id = path_params.get("inspection_id")

        if not inspection_id:
            return response(400, {"error": "inspection_id is required"})

        body = json.loads(event.get("body", "{}"))
        file_name = body.get("file_name")
        content_type = body.get("content_type", "image/jpeg")

        if not file_name:
            return response(400, {"error": "file_name is required"})

        existing = table.get_item(Key={"PK": f"INSPECTION#{inspection_id}", "SK": "METADATA"})
        if "Item" not in existing:
            return response(404, {"error": f"Inspection {inspection_id} not found"})

        image_id = str(uuid.uuid4())
        s3_key = f"inspections/{inspection_id}/images/{image_id}_{file_name}"

        presigned_url = s3.generate_presigned_url(
            ClientMethod="put_object",
            Params={"Bucket": BUCKET_NAME, "Key": s3_key, "ContentType": content_type},
            ExpiresIn=900,
        )

        table.put_item(Item={
            "PK": f"INSPECTION#{inspection_id}",
            "SK": f"IMAGE#{image_id}",
            "image_id": image_id,
            "inspection_id": inspection_id,
            "file_name": file_name,
            "content_type": content_type,
            "s3_key": s3_key,
            "s3_bucket": BUCKET_NAME,
            "upload_status": "PENDING",
            "created_at": datetime.now(timezone.utc).isoformat(),
        })

        return response(200, {
            "image_id": image_id,
            "upload_url": presigned_url,
            "s3_key": s3_key,
            "expires_in_seconds": 900,
            "content_type": content_type,
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        return response(500, {"error": "Internal server error"})


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps(body),
    }