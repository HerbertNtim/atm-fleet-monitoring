
from collections import Counter
from decimal import Decimal
from typing import Any

from atm_fleet_monitoring.infrastructure.dynamodb import DynamoDBRepository


def serialize(value: Any) -> Any:
    """Convert DynamoDB values into JSON-compatible Python values."""
    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)

    if isinstance(value, dict):
        return {key: serialize(item) for key, item in value.items()}

    if isinstance(value, list):
        return [serialize(item) for item in value]

    return value


def to_atm_status(item: dict) -> dict:
    """Map a DynamoDB ATM status item to the dashboard response format."""
    return {
        "atmId": item["atm_id"],
        "messageId": item["message_id"],
        "timestamp": item["timestamp"],
        "status": item["status"],
        "temperatureC": serialize(item.get("temperature_c")),
        "cashLevelPct": serialize(item["cash_level_pct"]),
        "connectivity": item["connectivity"],
        "hardwareStatus": item["hardware_status"],
        "detectedFaults": item.get("detected_faults", []),
        "dataSource": item["data_source"],
    }


def to_alarm_event(item: dict) -> dict:
    """Map a DynamoDB alarm event to the dashboard response format."""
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


def build_fleet_summary(statuses: list[dict]) -> dict:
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


def get_fleet_status(repository: DynamoDBRepository) -> list[dict]:
    return [
        to_atm_status(item)
        for item in repository.list_latest_statuses()
    ]


def get_atm_status(
    repository: DynamoDBRepository,
    atm_id: str,
) -> dict | None:
    if not isinstance(atm_id, str) or not atm_id.strip():
        raise ValueError("atmId must be a non-empty string")

    item = repository.get_latest_status(atm_id)

    return to_atm_status(item) if item else None


def get_alarm_events(repository: DynamoDBRepository) -> list[dict]:
    return [
        to_alarm_event(item)
        for item in repository.list_alarm_events()
    ]


def get_atm_alarm_events(
    repository: DynamoDBRepository,
    atm_id: str,
) -> list[dict]:
    if not isinstance(atm_id, str) or not atm_id.strip():
        raise ValueError("atmId must be a non-empty string")

    return [
        to_alarm_event(item)
        for item in repository.get_alarm_events(atm_id)
    ]


def get_fleet_summary(repository: DynamoDBRepository) -> dict:
    statuses = repository.list_latest_statuses()
    return build_fleet_summary(statuses)
