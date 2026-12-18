
import pytest

from atm_fleet_monitoring.schemas import (
    AlarmEvent,
    EventStatus,
    FaultCode,
    Severity,
)


def valid_alarm() -> dict:
    return {
        "schema_version": "1.0",
        "event_id": "EVT-ATM001-0001",
        "timestamp": "2026-12-18T10:30:00Z",
        "atm_id": "ATM-001",
        "fault_code": "HIGH_TEMPERATURE",
        "severity": "WARNING",
        "event_status": "ACTIVE",
        "message": "Simulated temperature exceeded the configured threshold.",
        "data_source": "SYNTHETIC_SIMULATION",
    }


def test_valid_alarm_event():
    event = AlarmEvent.from_dict(valid_alarm())

    assert event.event_id == "EVT-ATM001-0001"
    assert event.atm_id == "ATM-001"
    assert event.fault_code == FaultCode.HIGH_TEMPERATURE
    assert event.severity == Severity.WARNING
    assert event.event_status == EventStatus.ACTIVE


def test_resolved_alarm_event():
    data = valid_alarm()
    data["event_status"] = "RESOLVED"

    event = AlarmEvent.from_dict(data)

    assert event.event_status == EventStatus.RESOLVED


def test_invalid_fault_code_is_rejected():
    data = valid_alarm()
    data["fault_code"] = "UNKNOWN_FAULT"

    with pytest.raises(ValueError):
        AlarmEvent.from_dict(data)


def test_invalid_severity_is_rejected():
    data = valid_alarm()
    data["severity"] = "LOW"

    with pytest.raises(ValueError):
        AlarmEvent.from_dict(data)


def test_invalid_event_status_is_rejected():
    data = valid_alarm()
    data["event_status"] = "PENDING"

    with pytest.raises(ValueError):
        AlarmEvent.from_dict(data)


def test_empty_alarm_message_is_rejected():
    data = valid_alarm()
    data["message"] = "   "

    with pytest.raises(ValueError, match="message cannot be empty"):
        AlarmEvent.from_dict(data)


def test_naive_alarm_timestamp_is_rejected():
    data = valid_alarm()
    data["timestamp"] = "2026-12-18T10:30:00"

    with pytest.raises(ValueError, match="timezone"):
        AlarmEvent.from_dict(data)


def test_missing_alarm_field_is_rejected():
    data = valid_alarm()
    del data["atm_id"]

    with pytest.raises(ValueError, match="Missing required field"):
        AlarmEvent.from_dict(data)
