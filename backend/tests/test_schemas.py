import pytest

from atm_fleet_monitoring.schemas import (
    AtmStatus,
    Connectivity,
    FaultCode,
    HardwareStatus,
    TelemetryMessage,
)


def valid_telemetry() -> dict:
    return {
        "message_id": "MSG-ATM001-0001",
        "timestamp": "2026-12-18T10:30:00Z",
        "atm_id": "ATM-001",
        "status": "ONLINE",
        "temperature_c": 32.5,
        "cash_level_pct": 75.0,
        "connectivity": "CONNECTED",
        "hardware_status": "HEALTHY",
        "simulated_faults": [],
        "schema_version": "1.0",
        "data_source": "SYNTHETIC_SIMULATION",
    }

def test_valid_telemetry_message():
    message = TelemetryMessage.from_dict(valid_telemetry())

    assert message.atm_id == "ATM-001"
    assert message.temperature_c == 32.5
    assert message.status == AtmStatus.ONLINE
    assert message.connectivity == Connectivity.CONNECTED

def test_telemetry_with_simulated_hardware_fault():
    data = valid_telemetry()
    data["hardware_status"] = "FAULT"
    data["simulated_faults"] = ["HARDWARE_FAULT"]

    message = TelemetryMessage.from_dict(data)

    assert message.hardware_status == HardwareStatus.FAULT
    assert FaultCode.HARDWARE_FAULT in message.simulated_faults

def test_missing_temperature_is_allowed():
    data = valid_telemetry()
    data["temperature_c"] = None

    message = TelemetryMessage.from_dict(data)

    assert message.temperature_c is None

def test_invalid_cash_level_is_rejected():
    data = valid_telemetry()
    data["cash_level_pct"] = 120

    with pytest.raises(ValueError):
        TelemetryMessage.from_dict(data)

def test_invalid_connectivity_is_rejected():
    data = valid_telemetry()
    data["connectivity"] = "UNKNOWN"

    with pytest.raises(ValueError):
        TelemetryMessage.from_dict(data)

def test_missing_required_field_is_rejected():
    data = valid_telemetry()
    del data["atm_id"]

    with pytest.raises(ValueError, match="Missing required field"):
        TelemetryMessage.from_dict(data)

def test_nan_temperature_is_rejected():
    data = valid_telemetry()
    data["temperature_c"] = float("nan")

    with pytest.raises(ValueError, match="finite"):
        TelemetryMessage.from_dict(data)

def test_infinite_cash_level_is_rejected():
    data = valid_telemetry()
    data["cash_level_pct"] = float("inf")

    with pytest.raises(ValueError, match="finite"):
        TelemetryMessage.from_dict(data)

def test_boolean_temperature_is_rejected():
    data = valid_telemetry()
    data["temperature_c"] = True

    with pytest.raises(ValueError, match="temperature_c"):
        TelemetryMessage.from_dict(data)

def test_naive_timestamp_is_rejected():
    data = valid_telemetry()
    data["timestamp"] = "2026-12-18T10:30:00"

    with pytest.raises(ValueError, match="timezone"):
        TelemetryMessage.from_dict(data)

def test_non_string_timestamp_is_rejected():
    data = valid_telemetry()
    data["timestamp"] = 12345

    with pytest.raises(ValueError, match="timestamp must be a string"):
        TelemetryMessage.from_dict(data)

def test_invalid_simulated_fault_is_rejected():
    data = valid_telemetry()
    data["simulated_faults"] = ["UNKNOWN_FAULT"]

    with pytest.raises(ValueError):
        TelemetryMessage.from_dict(data)
