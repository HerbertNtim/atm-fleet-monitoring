
import math
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import TypeAlias

from atm_fleet_monitoring.mqtt.publisher import MqttPublisher
from atm_fleet_monitoring.schemas import AlarmEvent, TelemetryMessage
from atm_fleet_monitoring.simulator.dataset import DatasetResult

ReplayMessage: TypeAlias = TelemetryMessage | AlarmEvent


@dataclass(frozen=True, slots=True)
class ReplayFailure:
    """Details of a message that failed during replay."""

    timestamp: datetime
    atm_id: str
    message_type: str
    error: str


@dataclass(frozen=True, slots=True)
class ReplaySummary:
    """Summary of a completed dataset replay."""

    total_messages: int
    published_messages: int
    failed_messages: int
    failures: tuple[ReplayFailure, ...]

    @property
    def successful(self) -> bool:
        """Return whether every message was published successfully."""
        return self.failed_messages == 0


class DatasetReplayer:
    """Replay historical ATM telemetry and alarm events over MQTT."""

    def __init__(
        self,
        publisher: MqttPublisher,
        speed: float = 60.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        if (
            isinstance(speed, bool)
            or not isinstance(speed, (int, float))
            or not math.isfinite(speed)
            or speed <= 0
        ):
            raise ValueError("Replay speed must be a positive finite number.")

        if not callable(sleep):
            raise TypeError("Sleep dependency must be callable.")

        if not callable(getattr(publisher, "publish_telemetry", None)):
            raise TypeError("Publisher must provide publish_telemetry().")

        if not callable(getattr(publisher, "publish_alarm", None)):
            raise TypeError("Publisher must provide publish_alarm().")

        self._publisher = publisher
        self._speed = float(speed)
        self._sleep = sleep

    def _ordered_messages(
        self,
        dataset: DatasetResult,
    ) -> list[ReplayMessage]:
        """Validate and chronologically order dataset messages."""

        if not isinstance(dataset.telemetry, tuple):
            raise TypeError("Dataset telemetry must be a tuple.")

        if not isinstance(dataset.alarms, tuple):
            raise TypeError("Dataset alarms must be a tuple.")

        messages: list[ReplayMessage] = []

        for message in dataset.telemetry:
            if not isinstance(message, TelemetryMessage):
                raise TypeError(
                    "Dataset telemetry must contain only "
                    "TelemetryMessage instances."
                )

            self._validate_timestamp(message.timestamp)
            messages.append(message)

        for event in dataset.alarms:
            if not isinstance(event, AlarmEvent):
                raise TypeError(
                    "Dataset alarms must contain only AlarmEvent instances."
                )

            self._validate_timestamp(event.timestamp)
            messages.append(event)

        def sort_key(
            message: ReplayMessage,
        ) -> tuple[datetime, int, str, str]:
            if isinstance(message, TelemetryMessage):
                return (
                    message.timestamp,
                    0,
                    message.atm_id,
                    message.message_id,
                )

            return (
                message.timestamp,
                1,
                message.atm_id,
                message.event_id,
            )

        return sorted(messages, key=sort_key)

    @staticmethod
    def _validate_timestamp(timestamp: datetime) -> None:
        """Ensure a message timestamp is timezone-aware."""

        if (
            not isinstance(timestamp, datetime)
            or timestamp.tzinfo is None
            or timestamp.utcoffset() is None
        ):
            raise ValueError("Message timestamps must be timezone-aware.")

    def replay(self, dataset: DatasetResult) -> ReplaySummary:
        """Replay a dataset while preserving its original event timestamps."""

        if not isinstance(dataset, DatasetResult):
            raise TypeError("Expected a DatasetResult instance.")

        messages = self._ordered_messages(dataset)

        published_count = 0
        failures: list[ReplayFailure] = []
        previous_timestamp: datetime | None = None

        for message in messages:
            if previous_timestamp is not None:
                elapsed = (
                    message.timestamp - previous_timestamp
                ).total_seconds()

                delay = elapsed / self._speed

                if delay > 0:
                    self._sleep(delay)

            previous_timestamp = message.timestamp

            is_telemetry = isinstance(message, TelemetryMessage)

            try:
                if is_telemetry:
                    self._publisher.publish_telemetry(message)
                else:
                    self._publisher.publish_alarm(message)

                published_count += 1

            except Exception as exc:
                failures.append(
                    ReplayFailure(
                        timestamp=message.timestamp,
                        atm_id=message.atm_id,
                        message_type=(
                            "telemetry" if is_telemetry else "alarm"
                        ),
                        error=str(exc),
                    )
                )

        return ReplaySummary(
            total_messages=len(messages),
            published_messages=published_count,
            failed_messages=len(failures),
            failures=tuple(failures),
        )
