from datetime import UTC, datetime, timedelta
from unittest.mock import Mock, call

import pytest

from atm_fleet_monitoring.mqtt.replay import (
    DatasetReplayer,
    ReplayFailure,
    ReplaySummary,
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
from atm_fleet_monitoring.simulator.dataset import DatasetResult

START_TIME = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)


@pytest.fixture
def publisher():
    mock = Mock()
    mock.publish_telemetry = Mock()
    mock.publish_alarm = Mock()
    return mock


@pytest.fixture
def sleep():
    return Mock()


@pytest.fixture
def replayer(publisher, sleep):
    return DatasetReplayer(
        publisher=publisher,
        speed=60,
        sleep=sleep,
    )


def make_telemetry(
    message_id="msg-001",
    atm_id="ATM-001",
    timestamp=START_TIME,
):
    return TelemetryMessage(
        message_id=message_id,
        timestamp=timestamp,
        atm_id=atm_id,
        status=AtmStatus.ONLINE,
        temperature_c=32.5,
        cash_level_pct=75.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
    )


def make_alarm(
    event_id="event-001",
    atm_id="ATM-001",
    timestamp=START_TIME,
):
    return AlarmEvent(
        event_id=event_id,
        timestamp=timestamp,
        atm_id=atm_id,
        fault_code=FaultCode.HIGH_TEMPERATURE,
        severity=Severity.WARNING,
        event_status=EventStatus.ACTIVE,
        message="ATM temperature exceeded the demonstration threshold.",
    )


def make_dataset(telemetry=(), alarms=()):
    return DatasetResult(
        telemetry=tuple(telemetry),
        alarms=tuple(alarms),
    )


class TestDatasetReplayerConfiguration:
    def test_accepts_valid_configuration(self, publisher):
        replayer = DatasetReplayer(publisher, speed=120)

        assert replayer._speed == 120.0

    @pytest.mark.parametrize(
        "speed",
        [0, -1, -10.5, float("inf"), float("-inf"), float("nan"), True],
    )
    def test_rejects_invalid_speed(self, publisher, speed):
        with pytest.raises(
            ValueError,
            match="Replay speed must be a positive finite number",
        ):
            DatasetReplayer(publisher, speed=speed)

    @pytest.mark.parametrize("speed", ["60", None, object()])
    def test_rejects_non_numeric_speed(self, publisher, speed):
        with pytest.raises(
            ValueError,
            match="Replay speed must be a positive finite number",
        ):
            DatasetReplayer(publisher, speed=speed)

    def test_rejects_non_callable_sleep(self, publisher):
        with pytest.raises(
            TypeError,
            match="Sleep dependency must be callable",
        ):
            DatasetReplayer(publisher, sleep=None)

    def test_rejects_publisher_without_telemetry_method(self):
        invalid_publisher = Mock(spec=["publish_alarm"])

        with pytest.raises(
            TypeError,
            match="Publisher must provide publish_telemetry",
        ):
            DatasetReplayer(invalid_publisher)

    def test_rejects_publisher_without_alarm_method(self):
        invalid_publisher = Mock(spec=["publish_telemetry"])

        with pytest.raises(
            TypeError,
            match="Publisher must provide publish_alarm",
        ):
            DatasetReplayer(invalid_publisher)


class TestDatasetReplayerOrdering:
    def test_orders_messages_chronologically(self, replayer):
        later = START_TIME + timedelta(minutes=10)
        earlier = START_TIME + timedelta(minutes=5)

        dataset = make_dataset(
            telemetry=[
                make_telemetry("msg-003", timestamp=later),
                make_telemetry("msg-001", timestamp=START_TIME),
            ],
            alarms=[
                make_alarm("event-002", timestamp=earlier),
            ],
        )

        messages = replayer._ordered_messages(dataset)

        assert [message.timestamp for message in messages] == [
            START_TIME,
            earlier,
            later,
        ]

    def test_places_telemetry_before_alarm_at_same_timestamp(
        self,
        replayer,
    ):
        dataset = make_dataset(
            telemetry=[make_telemetry("msg-001")],
            alarms=[make_alarm("event-001")],
        )

        messages = replayer._ordered_messages(dataset)

        assert isinstance(messages[0], TelemetryMessage)
        assert isinstance(messages[1], AlarmEvent)

    def test_uses_atm_id_and_message_id_for_deterministic_order(
        self,
        replayer,
    ):
        dataset = make_dataset(
            telemetry=[
                make_telemetry("msg-002", atm_id="ATM-002"),
                make_telemetry("msg-003", atm_id="ATM-001"),
                make_telemetry("msg-001", atm_id="ATM-001"),
            ],
        )

        messages = replayer._ordered_messages(dataset)

        assert [(message.atm_id, message.message_id) for message in messages] == [
            ("ATM-001", "msg-001"),
            ("ATM-001", "msg-003"),
            ("ATM-002", "msg-002"),
        ]

    def test_rejects_non_tuple_telemetry_collection(self, replayer):
        dataset = DatasetResult(
            telemetry=[make_telemetry()],
            alarms=(),
        )

        with pytest.raises(
            TypeError,
            match="Dataset telemetry must be a tuple",
        ):
            replayer.replay(dataset)

    def test_rejects_non_tuple_alarm_collection(self, replayer):
        dataset = DatasetResult(
            telemetry=(),
            alarms=[make_alarm()],
        )

        with pytest.raises(
            TypeError,
            match="Dataset alarms must be a tuple",
        ):
            replayer.replay(dataset)

    def test_rejects_invalid_telemetry_record(self, replayer):
        dataset = DatasetResult(
            telemetry=("invalid-record",),
            alarms=(),
        )

        with pytest.raises(
            TypeError,
            match="Dataset telemetry must contain only",
        ):
            replayer.replay(dataset)

    def test_rejects_invalid_alarm_record(self, replayer):
        dataset = DatasetResult(
            telemetry=(),
            alarms=("invalid-record",),
        )

        with pytest.raises(
            TypeError,
            match="Dataset alarms must contain only",
        ):
            replayer.replay(dataset)


class TestDatasetReplayerExecution:
    def test_publishes_telemetry_messages(
        self,
        replayer,
        publisher,
    ):
        messages = [
            make_telemetry("msg-001"),
            make_telemetry(
                "msg-002",
                timestamp=START_TIME + timedelta(minutes=5),
            ),
        ]

        summary = replayer.replay(make_dataset(telemetry=messages))

        assert publisher.publish_telemetry.call_count == 2
        assert publisher.publish_alarm.call_count == 0
        assert summary.published_messages == 2
        assert summary.failed_messages == 0

    def test_publishes_alarm_events(
        self,
        replayer,
        publisher,
    ):
        events = [
            make_alarm("event-001"),
            make_alarm(
                "event-002",
                timestamp=START_TIME + timedelta(minutes=5),
            ),
        ]

        summary = replayer.replay(make_dataset(alarms=events))

        assert publisher.publish_alarm.call_count == 2
        assert publisher.publish_telemetry.call_count == 0
        assert summary.published_messages == 2
        assert summary.failed_messages == 0

    def test_replays_telemetry_and_alarms_in_chronological_order(
        self,
        replayer,
        publisher,
    ):
        telemetry = make_telemetry(
            "msg-002",
            timestamp=START_TIME + timedelta(minutes=10),
        )
        alarm = make_alarm(
            "event-001",
            timestamp=START_TIME + timedelta(minutes=5),
        )
        first_telemetry = make_telemetry("msg-001")

        summary = replayer.replay(
            make_dataset(
                telemetry=[telemetry, first_telemetry],
                alarms=[alarm],
            )
        )

        assert publisher.mock_calls == [
            call.publish_telemetry(first_telemetry),
            call.publish_alarm(alarm),
            call.publish_telemetry(telemetry),
        ]

        assert summary.published_messages == 3

    def test_calculates_replay_delays(
        self,
        publisher,
        sleep,
    ):
        replayer = DatasetReplayer(
            publisher=publisher,
            speed=60,
            sleep=sleep,
        )

        dataset = make_dataset(
            telemetry=[
                make_telemetry("msg-001"),
                make_telemetry(
                    "msg-002",
                    timestamp=START_TIME + timedelta(minutes=5),
                ),
                make_telemetry(
                    "msg-003",
                    timestamp=START_TIME + timedelta(minutes=15),
                ),
            ],
        )

        replayer.replay(dataset)

        assert sleep.call_args_list == [
            call(5.0),
            call(10.0),
        ]

    def test_accelerates_replay_using_speed_factor(
        self,
        publisher,
        sleep,
    ):
        replayer = DatasetReplayer(
            publisher=publisher,
            speed=300,
            sleep=sleep,
        )

        dataset = make_dataset(
            telemetry=[
                make_telemetry("msg-001"),
                make_telemetry(
                    "msg-002",
                    timestamp=START_TIME + timedelta(minutes=5),
                ),
            ],
        )

        replayer.replay(dataset)

        sleep.assert_called_once_with(1.0)

    def test_does_not_sleep_for_messages_with_same_timestamp(
        self,
        replayer,
        sleep,
    ):
        dataset = make_dataset(
            telemetry=[
                make_telemetry("msg-001"),
                make_telemetry("msg-002"),
            ],
        )

        replayer.replay(dataset)

        sleep.assert_not_called()

    def test_does_not_sleep_for_empty_dataset(
        self,
        replayer,
        sleep,
        publisher,
    ):
        summary = replayer.replay(make_dataset())

        sleep.assert_not_called()
        publisher.publish_telemetry.assert_not_called()
        publisher.publish_alarm.assert_not_called()
        assert summary.total_messages == 0


class TestDatasetReplayerFailures:
    def test_records_telemetry_publish_failure(
        self,
        replayer,
        publisher,
    ):
        publisher.publish_telemetry.side_effect = RuntimeError(
            "Telemetry publish failed"
        )

        message = make_telemetry()
        summary = replayer.replay(make_dataset(telemetry=[message]))

        assert summary.total_messages == 1
        assert summary.published_messages == 0
        assert summary.failed_messages == 1
        assert summary.successful is False

        assert summary.failures == (
            ReplayFailure(
                timestamp=message.timestamp,
                atm_id=message.atm_id,
                message_type="telemetry",
                error="Telemetry publish failed",
            ),
        )

    def test_records_alarm_publish_failure(
        self,
        replayer,
        publisher,
    ):
        publisher.publish_alarm.side_effect = RuntimeError("Alarm publish failed")

        event = make_alarm()
        summary = replayer.replay(make_dataset(alarms=[event]))

        assert summary.failed_messages == 1
        assert summary.failures[0].message_type == "alarm"
        assert summary.failures[0].error == "Alarm publish failed"

    def test_continues_after_a_publish_failure(
        self,
        replayer,
        publisher,
    ):
        publisher.publish_telemetry.side_effect = [
            RuntimeError("First publish failed"),
            None,
        ]

        messages = [
            make_telemetry("msg-001"),
            make_telemetry(
                "msg-002",
                timestamp=START_TIME + timedelta(minutes=5),
            ),
        ]

        summary = replayer.replay(make_dataset(telemetry=messages))

        assert publisher.publish_telemetry.call_count == 2
        assert summary.total_messages == 2
        assert summary.published_messages == 1
        assert summary.failed_messages == 1

    def test_returns_successful_summary_when_all_messages_publish(
        self,
        replayer,
    ):
        summary = replayer.replay(
            make_dataset(
                telemetry=[make_telemetry()],
                alarms=[make_alarm()],
            )
        )

        assert summary == ReplaySummary(
            total_messages=2,
            published_messages=2,
            failed_messages=0,
            failures=(),
        )
        assert summary.successful is True

    def test_rejects_invalid_dataset_argument(self, replayer):
        with pytest.raises(
            TypeError,
            match="Expected a DatasetResult instance",
        ):
            replayer.replay([])

    def test_rejects_naive_message_timestamp(self, replayer):
        naive_message = object.__new__(TelemetryMessage)

        object.__setattr__(naive_message, "message_id", "msg-naive")
        object.__setattr__(naive_message, "atm_id", "ATM-001")
        object.__setattr__(
            naive_message,
            "timestamp",
            datetime(2026, 12, 1, 10, 0),
        )

        with pytest.raises(
            ValueError,
            match="Message timestamps must be timezone-aware",
        ):
            replayer.replay(make_dataset(telemetry=[naive_message]))
