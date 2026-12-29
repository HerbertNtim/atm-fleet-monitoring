import json
import logging
import os
from collections.abc import Mapping
from typing import Any

from atm_fleet_monitoring.application.dashboard import (
    get_alarm_events,
    get_atm_alarm_events,
    get_atm_status,
    get_fleet_status,
    get_fleet_summary,
)
from atm_fleet_monitoring.infrastructure.dynamodb import DynamoDBRepository

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

_repository: DynamoDBRepository | None = None


def build_repository() -> DynamoDBRepository:
    import boto3

    latest_table_name = os.environ["ATM_LATEST_TABLE_NAME"]
    events_table_name = os.environ["ATM_EVENTS_TABLE_NAME"]

    dynamodb = boto3.resource("dynamodb")

    return DynamoDBRepository(
        latest_table=dynamodb.Table(latest_table_name),
        events_table=dynamodb.Table(events_table_name),
    )


def get_repository() -> DynamoDBRepository:
    global _repository

    if _repository is None:
        _repository = build_repository()

    return _repository


def _response(status_code: int, body: Any) -> dict:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type",
        },
        "body": json.dumps(body),
    }


def api_handler(event: dict[str, Any], context: Any) -> dict:
    """Handle API Gateway REST API proxy requests."""
    if not isinstance(event, Mapping):
        return _response(400, {"message": "Invalid request event"})

    method = event.get("httpMethod")
    resource = event.get("resource")
    path_parameters = event.get("pathParameters") or {}

    if method != "GET":
        return _response(405, {"message": "Method not allowed"})

    if not isinstance(path_parameters, Mapping):
        return _response(400, {"message": "Invalid path parameters"})

    try:
        repository = get_repository()

        if resource == "/fleet/status":
            result = get_fleet_status(repository)

        elif resource == "/fleet/summary":
            result = get_fleet_summary(repository)

        elif resource == "/atms/{atmId}":
            atm_id = path_parameters.get("atmId")

            if not isinstance(atm_id, str) or not atm_id.strip():
                return _response(400, {"message": "atmId is required"})

            result = get_atm_status(repository, atm_id)

            if result is None:
                return _response(404, {"message": "ATM not found"})

        elif resource == "/alarms":
            result = get_alarm_events(repository)

        elif resource == "/atms/{atmId}/alarms":
            atm_id = path_parameters.get("atmId")

            if not isinstance(atm_id, str) or not atm_id.strip():
                return _response(400, {"message": "atmId is required"})

            result = get_atm_alarm_events(repository, atm_id)

        else:
            return _response(404, {"message": "Resource not found"})

        return _response(200, result)

    except ValueError as exc:
        logger.warning("Invalid dashboard request: %s", exc)
        return _response(400, {"message": str(exc)})

    except Exception:
        logger.exception("Dashboard API request failed")
        return _response(500, {"message": "Internal server error"})
