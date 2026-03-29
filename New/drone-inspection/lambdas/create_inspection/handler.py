import json
import uuid
import boto3
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = "DroneInspections"
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body", "{}"))
        warehouse_id = body.get("warehouse_id")
        drone_id = body.get("drone_id")
        description = body.get("description", "")

        if not warehouse_id or not drone_id:
            return response(400, {"error": "warehouse_id and drone_id are required"})

        inspection_id = str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc).isoformat()

        inspection_data = {
            "inspection_id": inspection_id,
            "warehouse_id": warehouse_id,
            "drone_id": drone_id,
            "description": description,
            "status": "CREATED",
            "created_at": timestamp,
            "updated_at": timestamp,
        }

        # Item 1: primary record
        table.put_item(Item={
            "PK": f"INSPECTION#{inspection_id}",
            "SK": "METADATA",
            **inspection_data
        })

        # Item 2: warehouse index
        table.put_item(Item={
            "PK": f"WAREHOUSE#{warehouse_id}",
            "SK": f"INSPECTION#{inspection_id}",
            **inspection_data
        })

        # Item 3: drone index
        table.put_item(Item={
            "PK": f"DRONE#{drone_id}",
            "SK": f"INSPECTION#{inspection_id}",
            **inspection_data
        })

        return response(201, {
            "message": "Inspection created successfully",
            "inspection": inspection_data
        })

    except json.JSONDecodeError:
        return response(400, {"error": "Invalid JSON in request body"})
    except Exception as e:
        print(f"Error: {str(e)}")
        return response(500, {"error": "Internal server error"})


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body),
    }