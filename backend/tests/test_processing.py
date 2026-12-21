
from datetime import UTC, datetime

import pytest

from atm_fleet_monitoring.processing import FaultDetector, MessageProcessor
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


def make_telemetry(
    *,
    temperature_c: float | None = 30.0,
    cash_level_pct: float = 50.0,
    connectivity: Connectivity = Connectivity.CONNECTED,
    hardware_status: HardwareStatus = HardwareStatus.HEALTHY,
    simulated_faults: tuple[FaultCode, ...] = (),
) -> TelemetryMessage:
    return TelemetryMessage(
        message_id="message-001",
        timestamp=TIMESTAMP,
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=temperature_c,
        cash_level_pct=cash_level_pct,
        connectivity=connectivity,
        hardware_status=hardware_status,
        simulated_faults=simulated_faults,
    )


def make_alarm() -> AlarmEvent:
    return AlarmEvent(
        event_id="event-001",
        timestamp=TIMESTAMP,
        atm_id="ATM-001",
        fault_code=FaultCode.HIGH_TEMPERATURE,
        severity=Severity.WARNING,
        event_status=EventStatus.ACTIVE,
        message="ATM temperature is above the configured threshold.",
    )


class TestFaultDetector:
    def setup_method(self) -> None:
        self.detector = FaultDetector()

    def test_detects_no_faults_in_normal_telemetry(self) -> None:
        telemetry = make_telemetry()

        assert self.detector.detect(telemetry) == ()

    def test_detects_high_temperature(self) -> None:
        telemetry = make_telemetry(temperature_c=43.0)

        assert self.detector.detect(telemetry) == (
            FaultCode.HIGH_TEMPERATURE,
        )

    def test_detects_low_cash(self) -> None:
        telemetry = make_telemetry(cash_level_pct=12.0)

        assert self.detector.detect(telemetry) == (FaultCode.LOW_CASH,)

    def test_detects_network_disconnection(self) -> None:
        telemetry = make_telemetry(
            connectivity=Connectivity.DISCONNECTED,
        )

        assert self.detector.detect(telemetry) == (
            FaultCode.NETWORK_DISCONNECTED,
        )

    def test_detects_hardware_fault(self) -> None:
        telemetry = make_telemetry(
            hardware_status=HardwareStatus.FAULT,
        )

        assert self.detector.detect(telemetry) == (
            FaultCode.HARDWARE_FAULT,
        )

    def test_detects_invalid_temperature_reading(self) -> None:
        telemetry = make_telemetry(temperature_c=None)

        assert self.detector.detect(telemetry) == (
            FaultCode.SENSOR_READING_INVALID,
        )

    def test_detects_multiple_faults(self) -> None:
        telemetry = make_telemetry(
            temperature_c=44.0,
            cash_level_pct=10.0,
            connectivity=Connectivity.DISCONNECTED,
            hardware_status=HardwareStatus.FAULT,
        )

        assert set(self.detector.detect(telemetry)) == {
            FaultCode.HIGH_TEMPERATURE,
            FaultCode.LOW_CASH,
            FaultCode.NETWORK_DISCONNECTED,
            FaultCode.HARDWARE_FAULT,
        }

    def test_does_not_trust_simulated_faults(self) -> None:
        telemetry = make_telemetry(
            simulated_faults=(FaultCode.HIGH_TEMPERATURE,),
        )

        assert self.detector.detect(telemetry) == ()

    def test_rejects_invalid_telemetry_type(self) -> None:
        with pytest.raises(TypeError, match="TelemetryMessage"):
            self.detector.detect({"temperature_c": 44.0})  # type: ignore[arg-type]


class TestMessageProcessor:
    def setup_method(self) -> None:
        self.processor = MessageProcessor()

    def test_processes_normal_telemetry(self) -> None:
        telemetry = make_telemetry()

        result = self.processor.process_telemetry(telemetry.to_dict())

        assert result.telemetry == telemetry
        assert result.detected_faults == ()
        assert result.alarm_events == ()

    def test_generates_active_alarm_for_new_fault(self) -> None:
        telemetry = make_telemetry(temperature_c=44.0)

        result = self.processor.process_telemetry(telemetry.to_dict())

        assert result.detected_faults == (FaultCode.HIGH_TEMPERATURE,)
        assert len(result.alarm_events) == 1

        alarm = result.alarm_events[0]
        assert alarm.fault_code is FaultCode.HIGH_TEMPERATURE
        assert alarm.severity is Severity.WARNING
        assert alarm.event_status is EventStatus.ACTIVE
        assert alarm.atm_id == telemetry.atm_id
        assert alarm.timestamp == telemetry.timestamp

    def test_does_not_repeat_alarm_for_existing_fault(self) -> None:
        telemetry = make_telemetry(temperature_c=44.0)

        result = self.processor.process_telemetry(
            telemetry.to_dict(),
            previously_active_faults=(FaultCode.HIGH_TEMPERATURE,),
        )

        assert result.detected_faults == (FaultCode.HIGH_TEMPERATURE,)
        assert result.alarm_events == ()

    def test_generates_resolved_alarm_when_fault_clears(self) -> None:
        telemetry = make_telemetry(temperature_c=30.0)

        result = self.processor.process_telemetry(
            telemetry.to_dict(),
            previously_active_faults=(FaultCode.HIGH_TEMPERATURE,),
        )

        assert result.detected_faults == ()
        assert len(result.alarm_events) == 1

        alarm = result.alarm_events[0]
        assert alarm.fault_code is FaultCode.HIGH_TEMPERATURE
        assert alarm.event_status is EventStatus.RESOLVED

    def test_generates_events_for_multiple_fault_transitions(self) -> None:
        telemetry = make_telemetry(
            temperature_c=44.0,
            cash_level_pct=50.0,
        )

        result = self.processor.process_telemetry(
            telemetry.to_dict(),
            previously_active_faults=(FaultCode.LOW_CASH,),
        )

        assert set(result.detected_faults) == {
            FaultCode.HIGH_TEMPERATURE,
        }
        assert len(result.alarm_events) == 2

        events = {
            (event.fault_code, event.event_status)
            for event in result.alarm_events
        }

        assert events == {
            (FaultCode.HIGH_TEMPERATURE, EventStatus.ACTIVE),
            (FaultCode.LOW_CASH, EventStatus.RESOLVED),
        }

    def test_validates_alarm_payload(self) -> None:
        alarm = make_alarm()

        result = self.processor.process_alarm(alarm.to_dict())

        assert result == alarm

    def test_rejects_non_mapping_telemetry_payload(self) -> None:
        with pytest.raises(TypeError, match="mapping"):
            self.processor.process_telemetry("invalid")  # type: ignore[arg-type]

    def test_rejects_non_mapping_alarm_payload(self) -> None:
        with pytest.raises(TypeError, match="mapping"):
            self.processor.process_alarm("invalid")  # type: ignore[arg-type]

    def test_rejects_invalid_previous_fault_type(self) -> None:
        telemetry = make_telemetry()

        with pytest.raises(TypeError, match="tuple"):
            self.processor.process_telemetry(
                telemetry.to_dict(),
                previously_active_faults=[FaultCode.HIGH_TEMPERATURE],
            )  # type: ignore[arg-type]

    def test_rejects_duplicate_previous_faults(self) -> None:
        telemetry = make_telemetry()

        with pytest.raises(ValueError, match="duplicates"):
            self.processor.process_telemetry(
                telemetry.to_dict(),
                previously_active_faults=(
                    FaultCode.HIGH_TEMPERATURE,
                    FaultCode.HIGH_TEMPERATURE,
                ),
            )

    def test_rejects_invalid_telemetry_payload(self) -> None:
        with pytest.raises((TypeError, ValueError)):
            self.processor.process_telemetry(
                {"message_id": "message-001"},
            )

    def test_rejects_invalid_alarm_payload(self) -> None:
        with pytest.raises((TypeError, ValueError)):
            self.processor.process_alarm(
                {"event_id": "event-001"},
            )
