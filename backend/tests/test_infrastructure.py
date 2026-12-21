
import json
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from atm_fleet_monitoring.infrastructure import (
    DynamoDBRepository,
    S3TelemetryArchive,
    SnsAlarmNotifier,
)
from atm_fleet_monitoring.processing.message_processor import (
    TelemetryProcessingResult,
)
from atm_fleet_monitoring.schemas import (
    AlarmEvent,
    AtmStatus,
    Connectivity,
    EventStatus,
    FaultCode,
    HardwareStatus,
    Severity,
    TelemetryMessage,
)

TIMESTAMP = datetime(2026, 12, 21, 10, 0, tzinfo=UTC)


def make_telemetry() -> TelemetryMessage:
    return TelemetryMessage(
        message_id="message-001",
        timestamp=TIMESTAMP,
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=30.5,
        cash_level_pct=65.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
    )


def make_alarm(
    *,
    severity: Severity = Severity.CRITICAL,
    event_status: EventStatus = EventStatus.ACTIVE,
) -> AlarmEvent:
    return AlarmEvent(
        event_id="event-001",
        timestamp=TIMESTAMP,
        atm_id="ATM-001",
        fault_code=FaultCode.NETWORK_DISCONNECTED,
        severity=severity,
        event_status=event_status,
        message="ATM network connectivity is disconnected.",
    )


def make_result() -> TelemetryProcessingResult:
    return TelemetryProcessingResult(
        telemetry=make_telemetry(),
        detected_faults=(),
        alarm_events=(),
    )


class FakeTable:
    def __init__(self) -> None:
        self.items: list[dict] = []
        self.last_kwargs: dict | None = None
        self.error: Exception | None = None

    def put_item(self, **kwargs: dict) -> dict:
        self.last_kwargs = kwargs

        if self.error is not None:
            raise self.error

        self.items.append(kwargs["Item"])
        return {"ResponseMetadata": {"HTTPStatusCode": 200}}


class FakeS3Client:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def put_object(self, **kwargs: dict) -> dict:
        self.calls.append(kwargs)
        return {"ETag": "test-etag"}


class FakeSnsClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def publish(self, **kwargs: dict) -> dict:
        self.calls.append(kwargs)
        return {"MessageId": "test-message-id"}


class ConditionalCheckFailed(Exception):
    response = {
        "Error": {
            "Code": "ConditionalCheckFailedException",
        },
    }


class TestDynamoDBRepository:
    def setup_method(self) -> None:
        self.latest_table = FakeTable()
        self.events_table = FakeTable()
        self.repository = DynamoDBRepository(
            latest_table=self.latest_table,
            events_table=self.events_table,
        )

    def test_saves_latest_telemetry(self) -> None:
        result = make_result()

        saved = self.repository.save_latest_status(result)

        assert saved is True
        assert len(self.latest_table.items) == 1

        item = self.latest_table.items[0]

        assert item["atm_id"] == "ATM-001"
        assert item["message_id"] == "message-001"
        assert item["temperature_c"] == Decimal("30.5")
        assert item["cash_level_pct"] == Decimal("65.0")
        assert item["detected_faults"] == []

    def test_uses_conditional_write_for_latest_status(self) -> None:
        self.repository.save_latest_status(make_result())

        kwargs = self.latest_table.last_kwargs

        assert kwargs is not None
        assert "ConditionExpression" in kwargs
        assert kwargs["ExpressionAttributeNames"] == {
            "#timestamp": "timestamp",
        }

    def test_ignores_older_telemetry(self) -> None:
        self.latest_table.error = ConditionalCheckFailed()

        saved = self.repository.save_latest_status(make_result())

        assert saved is False
        assert self.latest_table.items == []

    def test_propagates_other_dynamodb_errors(self) -> None:
        self.latest_table.error = RuntimeError("DynamoDB unavailable")

        with pytest.raises(RuntimeError, match="unavailable"):
            self.repository.save_latest_status(make_result())

    def test_saves_alarm_events(self) -> None:
        alarm = make_alarm()

        count = self.repository.save_alarm_events((alarm,))

        assert count == 1
        assert len(self.events_table.items) == 1

        item = self.events_table.items[0]

        assert item["atm_id"] == "ATM-001"
        assert item["event_id"] == "event-001"
        assert item["event_key"] == (
            f"{TIMESTAMP.isoformat()}#event-001"
        )

    def test_saves_multiple_alarm_events(self) -> None:
        first = make_alarm()
        second = make_alarm(
            severity=Severity.WARNING,
        )

        count = self.repository.save_alarm_events((first, second))

        assert count == 2
        assert len(self.events_table.items) == 2

    def test_handles_empty_alarm_events(self) -> None:
        count = self.repository.save_alarm_events(())

        assert count == 0
        assert self.events_table.items == []

    def test_rejects_invalid_processing_result(self) -> None:
        with pytest.raises(TypeError, match="TelemetryProcessingResult"):
            self.repository.save_latest_status({})  # type: ignore[arg-type]

    def test_rejects_invalid_alarm_collection(self) -> None:
        with pytest.raises(TypeError, match="tuple"):
            self.repository.save_alarm_events([])  # type: ignore[arg-type]

    def test_rejects_invalid_alarm_items(self) -> None:
        with pytest.raises(TypeError, match="AlarmEvent"):
            self.repository.save_alarm_events(("invalid",))  # type: ignore[arg-type]


class TestS3TelemetryArchive:
    def setup_method(self) -> None:
        self.client = FakeS3Client()
        self.archive = S3TelemetryArchive(
            s3_client=self.client,
            bucket_name="atm-telemetry-archive",
        )

    def test_archives_telemetry(self) -> None:
        telemetry = make_telemetry()

        key = self.archive.archive_telemetry(telemetry)

        assert key == (
            "telemetry/2026/12/21/ATM-001/message-001.json"
        )

        assert len(self.client.calls) == 1

        request = self.client.calls[0]

        assert request["Bucket"] == "atm-telemetry-archive"
        assert request["Key"] == key
        assert request["ContentType"] == "application/json"

        archived = json.loads(request["Body"].decode("utf-8"))

        assert archived["message_id"] == "message-001"
        assert archived["atm_id"] == "ATM-001"

    def test_rejects_empty_bucket_name(self) -> None:
        with pytest.raises(ValueError, match="bucket_name"):
            S3TelemetryArchive(
                s3_client=self.client,
                bucket_name=" ",
            )

    def test_rejects_invalid_telemetry(self) -> None:
        with pytest.raises(TypeError, match="TelemetryMessage"):
            self.archive.archive_telemetry({})  # type: ignore[arg-type]


class TestSnsAlarmNotifier:
    def setup_method(self) -> None:
        self.client = FakeSnsClient()
        self.notifier = SnsAlarmNotifier(
            sns_client=self.client,
            topic_arn="arn:aws:sns:us-east-1:123456789012:atm-alerts",
        )

    def test_publishes_critical_active_alarm(self) -> None:
        alarm = make_alarm()

        published = self.notifier.notify(alarm)

        assert published is True
        assert len(self.client.calls) == 1

        request = self.client.calls[0]

        assert request["TopicArn"].endswith(":atm-alerts")
        assert request["Subject"] == "Critical ATM Alert: ATM-001"

        message = json.loads(request["Message"])

        assert message["event_id"] == "event-001"
        assert message["severity"] == "CRITICAL"
        assert message["event_status"] == "ACTIVE"

    def test_does_not_publish_warning_alarm(self) -> None:
        alarm = make_alarm(severity=Severity.WARNING)

        published = self.notifier.notify(alarm)

        assert published is False
        assert self.client.calls == []

    def test_does_not_publish_resolved_critical_alarm(self) -> None:
        alarm = make_alarm(event_status=EventStatus.RESOLVED)

        published = self.notifier.notify(alarm)

        assert published is False
        assert self.client.calls == []

    def test_rejects_empty_topic_arn(self) -> None:
        with pytest.raises(ValueError, match="topic_arn"):
            SnsAlarmNotifier(
                sns_client=self.client,
                topic_arn=" ",
            )

    def test_rejects_invalid_alarm(self) -> None:
        with pytest.raises(TypeError, match="AlarmEvent"):
            self.notifier.notify({})  # type: ignore[arg-type]
