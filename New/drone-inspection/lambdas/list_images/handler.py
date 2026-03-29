import json
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("DroneInspections")


def lambda_handler(event, context):
    try:
        path_params = event.get("pathParameters") or {}
        inspection_id = path_params.get("inspection_id")

        if not inspection_id:
            return response(400, {"error": "inspection_id is required"})

        existing = table.get_item(Key={"PK": f"INSPECTION#{inspection_id}", "SK": "METADATA"})
        if "Item" not in existing:
            return response(404, {"error": f"Inspection {inspection_id} not found"})

        result = table.query(
            KeyConditionExpression=Key("PK").eq(f"INSPECTION#{inspection_id}")
            & Key("SK").begins_with("IMAGE#")
        )

        cleaned = [{k: v for k, v in item.items() if k not in ("PK", "SK")} for item in result.get("Items", [])]

        return response(200, {"inspection_id": inspection_id, "count": len(cleaned), "images": cleaned})

    except Exception as e:
        print(f"Error: {str(e)}")
        return response(500, {"error": "Internal server error"})


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps(body),
    }