import json
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("DroneInspections")


def lambda_handler(event, context):
    try:
        path_params = event.get("pathParameters") or {}
        warehouse_id = path_params.get("warehouse_id")

        if not warehouse_id:
            return response(400, {"error": "warehouse_id is required"})

        result = table.query(
            KeyConditionExpression=Key("PK").eq(f"WAREHOUSE#{warehouse_id}")
            & Key("SK").begins_with("INSPECTION#")
        )

        cleaned = [{k: v for k, v in item.items() if k not in ("PK", "SK")} for item in result.get("Items", [])]

        return response(200, {"warehouse_id": warehouse_id, "count": len(cleaned), "inspections": cleaned})

    except Exception as e:
        print(f"Error: {str(e)}")
        return response(500, {"error": "Internal server error"})


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps(body),
    }