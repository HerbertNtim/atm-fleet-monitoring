from collections.abc import Mapping
from dataclasses import dataclass
from uuid import uuid4

from atm_fleet_monitoring.processing.fault_detector import FaultDetector
from atm_fleet_monitoring.schemas import (
    AlarmEvent,
    EventStatus,
    FaultCode,
    Severity,
    TelemetryMessage,
)

FAULT_SEVERITY = {
    FaultCode.HIGH_TEMPERATURE: Severity.WARNING,
    FaultCode.LOW_CASH: Severity.WARNING,
    FaultCode.NETWORK_DISCONNECTED: Severity.CRITICAL,
    FaultCode.HARDWARE_FAULT: Severity.CRITICAL,
    FaultCode.SENSOR_READING_INVALID: Severity.WARNING,
}

FAULT_MESSAGES = {
    FaultCode.HIGH_TEMPERATURE: "ATM temperature is above the configured threshold.",
    FaultCode.LOW_CASH: "ATM cash level is below the configured threshold.",
    FaultCode.NETWORK_DISCONNECTED: "ATM network connectivity is disconnected.",
    FaultCode.HARDWARE_FAULT: "ATM hardware fault has been detected.",
    FaultCode.SENSOR_READING_INVALID: "ATM temperature reading is unavailable.",
}


@dataclass(frozen=True)
class TelemetryProcessingResult:
    """Result of processing one telemetry message."""

    telemetry: TelemetryMessage
    detected_faults: tuple[FaultCode, ...]
    alarm_events: tuple[AlarmEvent, ...]


class MessageProcessor:
    """Validate and process incoming ATM messages."""

    def __init__(self, fault_detector: FaultDetector | None = None) -> None:
        self._fault_detector = fault_detector or FaultDetector()

    def process_telemetry(
        self,
        payload: Mapping[str, object],
        previously_active_faults: tuple[FaultCode, ...] = (),
    ) -> TelemetryProcessingResult:
        """Validate telemetry, detect faults and generate transition events."""

        if not isinstance(payload, Mapping):
            raise TypeError("Telemetry payload must be a mapping")

        self._validate_previous_faults(previously_active_faults)

        telemetry = TelemetryMessage.from_dict(dict(payload))
        detected_faults = self._fault_detector.detect(telemetry)

        previous = set(previously_active_faults)
        current = set(detected_faults)

        activated = current - previous
        resolved = previous - current

        alarm_events = tuple(
            self._create_alarm(
                telemetry=telemetry,
                fault_code=fault_code,
                event_status=event_status,
            )
            for event_status, fault_codes in (
                (EventStatus.ACTIVE, activated),
                (EventStatus.RESOLVED, resolved),
            )
            for fault_code in FaultCode
            if fault_code in fault_codes
        )

        return TelemetryProcessingResult(
            telemetry=telemetry,
            detected_faults=detected_faults,
            alarm_events=alarm_events,
        )

    def process_alarm(self, payload: Mapping[str, object]) -> AlarmEvent:
        """Validate an incoming alarm message."""

        if not isinstance(payload, Mapping):
            raise TypeError("Alarm payload must be a mapping")

        return AlarmEvent.from_dict(dict(payload))

    @staticmethod
    def _validate_previous_faults(
        faults: tuple[FaultCode, ...],
    ) -> None:
        if not isinstance(faults, tuple):
            raise TypeError("previously_active_faults must be a tuple")

        if any(not isinstance(fault, FaultCode) for fault in faults):
            raise TypeError("previously_active_faults must contain FaultCode values")

        if len(faults) != len(set(faults)):
            raise ValueError("previously_active_faults must not contain duplicates")

    @staticmethod
    def _create_alarm(
        telemetry: TelemetryMessage,
        fault_code: FaultCode,
        event_status: EventStatus,
    ) -> AlarmEvent:
        return AlarmEvent(
            event_id=str(uuid4()),
            timestamp=telemetry.timestamp,
            atm_id=telemetry.atm_id,
            fault_code=fault_code,
            severity=FAULT_SEVERITY[fault_code],
            event_status=event_status,
            message=FAULT_MESSAGES[fault_code],
        )
