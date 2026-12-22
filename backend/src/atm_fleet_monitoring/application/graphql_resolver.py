
from collections import Counter
from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from atm_fleet_monitoring.infrastructure.dynamodb import DynamoDBRepository


def _serialize(value: Any) -> Any:
    """Convert DynamoDB values into JSON-compatible Python values."""

    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)

    if isinstance(value, dict):
        return {key: _serialize(item) for key, item in value.items()}

    if isinstance(value, list):
        return [_serialize(item) for item in value]

    return value


def _to_atm_status(item: dict) -> dict:
    """Map a DynamoDB ATM status item to the GraphQL type."""

    return {
        "atmId": item["atm_id"],
        "messageId": item["message_id"],
        "timestamp": item["timestamp"],
        "status": item["status"],
        "temperatureC": _serialize(item.get("temperature_c")),
        "cashLevelPct": _serialize(item["cash_level_pct"]),
        "connectivity": item["connectivity"],
        "hardwareStatus": item["hardware_status"],
        "detectedFaults": item.get("detected_faults", []),
        "dataSource": item["data_source"],
    }


def _to_alarm_event(item: dict) -> dict:
    """Map a DynamoDB alarm event item to the GraphQL type."""

    return {
        "eventId": item["event_id"],
        "timestamp": item["timestamp"],
        "atmId": item["atm_id"],
        "faultCode": item["fault_code"],
        "severity": item["severity"],
        "eventStatus": item["event_status"],
        "message": item["message"],
        "dataSource": item["data_source"],
    }


def _build_fleet_summary(statuses: list[dict]) -> dict:
    """Calculate fleet health and active fault counts."""

    status_counts = Counter(item["status"] for item in statuses)
    fault_counts: Counter[str] = Counter()

    for item in statuses:
        fault_counts.update(set(item.get("detected_faults", [])))

    return {
        "totalAtms": len(statuses),
        "onlineAtms": status_counts["ONLINE"],
        "offlineAtms": status_counts["OFFLINE"],
        "degradedAtms": status_counts["DEGRADED"],
        "faultCounts": [
            {
                "faultCode": fault_code,
                "atmCount": count,
            }
            for fault_code, count in sorted(fault_counts.items())
        ],
    }


def resolve_graphql_field(
    event: Mapping[str, Any],
    repository: DynamoDBRepository,
) -> Any:
    """Resolve an AppSync GraphQL field using the DynamoDB repository."""

    if not isinstance(event, Mapping):
        raise TypeError("event must be a mapping")

    info = event.get("info")
    arguments = event.get("arguments", {})

    if not isinstance(info, Mapping):
        raise ValueError("AppSync event must contain an info object")

    if not isinstance(arguments, Mapping):
        raise ValueError("AppSync arguments must be a mapping")

    field_name = info.get("fieldName")

    if field_name == "fleetStatus":
        statuses = repository.list_latest_statuses()
        return [_to_atm_status(item) for item in statuses]

    if field_name == "atmStatus":
        atm_id = arguments.get("atmId")
        if not isinstance(atm_id, str) or not atm_id.strip():
            raise ValueError("atmId must be a non-empty string")

        item = repository.get_latest_status(atm_id)
        return _to_atm_status(item) if item else None

    if field_name == "alarmEvents":
        events = repository.list_alarm_events()
        return [_to_alarm_event(item) for item in events]

    if field_name == "atmAlarmEvents":
        atm_id = arguments.get("atmId")
        if not isinstance(atm_id, str) or not atm_id.strip():
            raise ValueError("atmId must be a non-empty string")

        events = repository.get_alarm_events(atm_id)
        return [_to_alarm_event(item) for item in events]

    if field_name == "fleetSummary":
        statuses = repository.list_latest_statuses()
        return _build_fleet_summary(statuses)

    raise ValueError(f"Unsupported GraphQL field: {field_name}")
