import json
from typing import Any

from atm_fleet_monitoring.schemas import (
    AlarmEvent,
    EventStatus,
    Severity,
)


class SnsAlarmNotifier:
    """Publish critical ATM alarms to an SNS topic."""

    def __init__(
        self,
        sns_client: Any,
        topic_arn: str,
    ) -> None:
        if not isinstance(topic_arn, str) or not topic_arn.strip():
            raise ValueError("topic_arn must be a non-empty string")

        self._sns_client = sns_client
        self._topic_arn = topic_arn

    def notify(self, event: AlarmEvent) -> bool:
        """Publish a critical active alarm; ignore other alarm events."""

        if not isinstance(event, AlarmEvent):
            raise TypeError("event must be an AlarmEvent instance")

        if (
            event.severity is not Severity.CRITICAL
            or event.event_status is not EventStatus.ACTIVE
        ):
            return False

        message = {
            "event_id": event.event_id,
            "timestamp": event.timestamp.isoformat(),
            "atm_id": event.atm_id,
            "fault_code": event.fault_code.value,
            "severity": event.severity.value,
            "event_status": event.event_status.value,
            "message": event.message,
            "data_source": event.data_source,
        }

        self._sns_client.publish(
            TopicArn=self._topic_arn,
            Subject=f"Critical ATM Alert: {event.atm_id}",
            Message=json.dumps(
                message,
                separators=(",", ":"),
                ensure_ascii=False,
            ),
        )

        return True
