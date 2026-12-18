
import json
from datetime import UTC, datetime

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


def test_telemetry_to_dict():
    telemetry = TelemetryMessage(
        message_id="MSG-ATM001-0001",
        timestamp=datetime(2026, 12, 18, 10, 30, tzinfo=UTC),
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=32.5,
        cash_level_pct=75.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
    )

    data = telemetry.to_dict()

    assert data["message_id"] == "MSG-ATM001-0001"
    assert data["status"] == "ONLINE"
    assert data["timestamp"] == "2026-12-18T10:30:00Z"
    assert data["simulated_faults"] == []


def test_alarm_to_dict():
    alarm = AlarmEvent(
        event_id="EVT-ATM001-0001",
        timestamp=datetime(2026, 12, 18, 10, 30, tzinfo=UTC),
        atm_id="ATM-001",
        fault_code=FaultCode.HIGH_TEMPERATURE,
        severity=Severity.WARNING,
        event_status=EventStatus.ACTIVE,
        message="Temperature exceeded the configured threshold.",
    )

    data = alarm.to_dict()

    assert data["event_id"] == "EVT-ATM001-0001"
    assert data["fault_code"] == "HIGH_TEMPERATURE"
    assert data["severity"] == "WARNING"
    assert data["event_status"] == "ACTIVE"


def test_telemetry_timestamp_is_normalized_to_utc():
    telemetry = TelemetryMessage(
        message_id="MSG-ATM001-0002",
        timestamp=datetime.fromisoformat("2026-12-18T13:30:00+03:00"),
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=32.5,
        cash_level_pct=75.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
    )

    assert telemetry.to_dict()["timestamp"] == "2026-12-18T10:30:00Z"


def test_telemetry_round_trip():
    telemetry = TelemetryMessage(
        message_id="MSG-ATM001-0003",
        timestamp=datetime(2026, 12, 18, 10, 30, tzinfo=UTC),
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=32.5,
        cash_level_pct=75.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
        simulated_faults=(FaultCode.LOW_CASH,),
    )

    serialized = telemetry.to_dict()
    restored = TelemetryMessage.from_dict(serialized)

    assert restored == telemetry


def test_alarm_round_trip():
    alarm = AlarmEvent(
        event_id="EVT-ATM001-0002",
        timestamp=datetime(2026, 12, 18, 10, 30, tzinfo=UTC),
        atm_id="ATM-001",
        fault_code=FaultCode.HARDWARE_FAULT,
        severity=Severity.CRITICAL,
        event_status=EventStatus.RESOLVED,
        message="Hardware fault has been resolved.",
    )

    serialized = alarm.to_dict()
    restored = AlarmEvent.from_dict(serialized)

    assert restored == alarm


def test_telemetry_dictionary_is_json_serializable():
    telemetry = TelemetryMessage(
        message_id="MSG-ATM001-0004",
        timestamp=datetime(2026, 12, 18, 10, 30, tzinfo=UTC),
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=32.5,
        cash_level_pct=75.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
    )

    payload = json.dumps(telemetry.to_dict())

    assert isinstance(payload, str)
    assert json.loads(payload)["atm_id"] == "ATM-001"
