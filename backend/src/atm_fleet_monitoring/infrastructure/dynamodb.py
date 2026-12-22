
from decimal import Decimal
from typing import Any

from boto3.dynamodb.conditions import Key

from atm_fleet_monitoring.processing.message_processor import (
    TelemetryProcessingResult,
)
from atm_fleet_monitoring.schemas import AlarmEvent, FaultCode


def _to_dynamodb_value(value: Any) -> Any:
    """Convert Python floating-point values to DynamoDB-compatible Decimal."""
    if isinstance(value, float):
        return Decimal(str(value))

    if isinstance(value, dict):
        return {key: _to_dynamodb_value(item) for key, item in value.items()}

    if isinstance(value, list):
        return [_to_dynamodb_value(item) for item in value]

    if isinstance(value, tuple):
        return [_to_dynamodb_value(item) for item in value]

    return value


class DynamoDBRepository:
    """Persist and retrieve ATM status and alarm events."""

    def __init__(
        self,
        latest_table: Any,
        events_table: Any,
    ) -> None:
        self._latest_table = latest_table
        self._events_table = events_table

    def save_latest_status(
        self,
        result: TelemetryProcessingResult,
    ) -> bool:
        """Save the latest ATM status without overwriting newer telemetry."""

        if not isinstance(result, TelemetryProcessingResult):
            raise TypeError("result must be a TelemetryProcessingResult instance")

        telemetry = result.telemetry

        item = {
            **telemetry.to_dict(),
            "detected_faults": [fault.value for fault in result.detected_faults],
        }

        item = _to_dynamodb_value(item)

        try:
            self._latest_table.put_item(
                Item=item,
                ConditionExpression=(
                    "attribute_not_exists(#timestamp) OR #timestamp < :timestamp"
                ),
                ExpressionAttributeNames={
                    "#timestamp": "timestamp",
                },
                ExpressionAttributeValues={
                    ":timestamp": item["timestamp"],
                },
            )
        except Exception as exc:
            error_code = getattr(exc, "response", {}).get("Error", {}).get("Code")

            if error_code == "ConditionalCheckFailedException":
                return False

            raise

        return True

    def save_alarm_events(
        self,
        events: tuple[AlarmEvent, ...],
    ) -> int:
        """Persist alarm events and return the number saved."""

        if not isinstance(events, tuple):
            raise TypeError("events must be a tuple")

        if any(not isinstance(event, AlarmEvent) for event in events):
            raise TypeError("events must contain AlarmEvent instances")

        for event in events:
            item = event.to_dict()
            item["event_key"] = f"{event.timestamp.isoformat()}#{event.event_id}"
            self._events_table.put_item(Item=item)

        return len(events)

    def get_latest_status(self, atm_id: str) -> dict | None:
        """Retrieve the latest stored status for an ATM."""

        if not isinstance(atm_id, str) or not atm_id.strip():
            raise ValueError("atm_id must be a non-empty string")

        response = self._latest_table.get_item(
            Key={"atm_id": atm_id},
            ConsistentRead=True,
        )

        return response.get("Item")

    def list_latest_statuses(self) -> list[dict]:
        """Retrieve the latest status of every ATM, handling pagination."""

        items: list[dict] = []
        scan_kwargs: dict[str, Any] = {}

        while True:
            response = self._latest_table.scan(**scan_kwargs)
            items.extend(response.get("Items", []))

            last_key = response.get("LastEvaluatedKey")
            if not last_key:
                break

            scan_kwargs["ExclusiveStartKey"] = last_key

        return items

    def get_alarm_events(self, atm_id: str) -> list[dict]:
        """Retrieve all alarm events for one ATM, newest first."""

        if not isinstance(atm_id, str) or not atm_id.strip():
            raise ValueError("atm_id must be a non-empty string")

        items: list[dict] = []
        query_kwargs: dict[str, Any] = {
            "KeyConditionExpression": Key("atm_id").eq(atm_id),
            "ScanIndexForward": False,
        }

        while True:
            response = self._events_table.query(**query_kwargs)
            items.extend(response.get("Items", []))

            last_key = response.get("LastEvaluatedKey")
            if not last_key:
                break

            query_kwargs["ExclusiveStartKey"] = last_key

        return items

    def list_alarm_events(self) -> list[dict]:
        """Retrieve all fleet alarm events, newest first."""

        items: list[dict] = []
        scan_kwargs: dict[str, Any] = {}

        while True:
            response = self._events_table.scan(**scan_kwargs)
            items.extend(response.get("Items", []))

            last_key = response.get("LastEvaluatedKey")
            if not last_key:
                break

            scan_kwargs["ExclusiveStartKey"] = last_key

        return sorted(
            items,
            key=lambda item: item.get("event_key", ""),
            reverse=True,
        )

    def get_active_faults(self, atm_id: str) -> tuple[FaultCode, ...]:
        """Retrieve the previously detected active faults for an ATM."""

        item = self.get_latest_status(atm_id)

        if item is None:
            return ()

        stored_faults = item.get("detected_faults", [])

        if not isinstance(stored_faults, list):
            raise ValueError("Stored detected_faults must be a list")

        try:
            return tuple(FaultCode(fault) for fault in stored_faults)
        except ValueError as exc:
            raise ValueError("DynamoDB contains an unknown fault code") from exc
