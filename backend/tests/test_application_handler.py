from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from atm_fleet_monitoring.application.handlers import (
    AlarmApplicationServices,
    TelemetryApplicationServices,
    process_alarm_event,
    process_telemetry_event,
)
from atm_fleet_monitoring.processing.message_processor import MessageProcessor
from atm_fleet_monitoring.schemas import (
    AlarmEvent,
    EventStatus,
    FaultCode,
    Severity,
)


@pytest.fixture
def telemetry_services():
    return TelemetryApplicationServices(
        processor=MessageProcessor(),
        repository=Mock(),
        archive=Mock(),
        notifier=Mock(),
    )


@pytest.fixture
def alarm_services():
    return AlarmApplicationServices(
        processor=MessageProcessor(),
        repository=Mock(),
    )


def make_telemetry(
    *,
    message_id="msg-001",
    timestamp="2026-12-01T10:00:00+00:00",
    temperature=30.0,
    cash_level=80.0,
    connectivity="CONNECTED",
    hardware_status="HEALTHY",
    simulated_faults=None,
):
    return {
        "schema_version": "1.0",
        "message_id": message_id,
        "timestamp": timestamp,
        "atm_id": "ATM-001",
        "status": "ONLINE",
        "temperature_c": temperature,
        "cash_level_pct": cash_level,
        "connectivity": connectivity,
        "hardware_status": hardware_status,
        "simulated_faults": simulated_faults or [],
        "data_source": "SYNTHETIC_SIMULATION",
    }


def make_alarm():
    return AlarmEvent(
        event_id="event-001",
        timestamp=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
        atm_id="ATM-001",
        fault_code=FaultCode.HIGH_TEMPERATURE,
        severity=Severity.WARNING,
        event_status=EventStatus.ACTIVE,
        message="High temperature detected",
    ).to_dict()


def test_processes_normal_telemetry(telemetry_services):
    services = telemetry_services
    services.repository.get_latest_status.return_value = None
    services.repository.get_active_faults.return_value = ()
    services.archive.archive_telemetry.return_value = (
        "telemetry/2026/12/01/ATM-001/msg-001.json"
    )
    services.repository.save_latest_status.return_value = True

    result = process_telemetry_event(
        make_telemetry(),
        services,
    )

    assert result["status"] == "processed"
    assert result["atm_id"] == "ATM-001"
    assert result["detected_faults"] == []
    assert result["alarm_events_created"] == 0

    services.archive.archive_telemetry.assert_called_once()
    services.repository.save_latest_status.assert_called_once()
    services.repository.save_alarm_events.assert_not_called()
    services.notifier.notify.assert_not_called()


def test_detects_and_processes_high_temperature(telemetry_services):
    services = telemetry_services
    services.repository.get_latest_status.return_value = None
    services.repository.get_active_faults.return_value = ()
    services.archive.archive_telemetry.return_value = "archive-key"
    services.repository.save_latest_status.return_value = True

    result = process_telemetry_event(
        make_telemetry(temperature=45.0),
        services,
    )

    assert result["detected_faults"] == [FaultCode.HIGH_TEMPERATURE.value]
    assert result["alarm_events_created"] == 1

    services.repository.save_alarm_events.assert_called_once()
    services.notifier.notify.assert_called_once()


def test_does_not_process_duplicate_message(telemetry_services):
    services = telemetry_services
    services.repository.get_latest_status.return_value = {
        "message_id": "msg-001",
        "timestamp": "2026-12-01T10:00:00+00:00",
    }

    result = process_telemetry_event(
        make_telemetry(),
        services,
    )

    assert result["status"] == "duplicate"

    services.repository.get_active_faults.assert_not_called()
    services.archive.archive_telemetry.assert_not_called()
    services.repository.save_latest_status.assert_not_called()


def test_does_not_process_stale_message(telemetry_services):
    services = telemetry_services
    services.repository.get_latest_status.return_value = {
        "message_id": "msg-002",
        "timestamp": "2026-12-01T11:00:00+00:00",
    }

    result = process_telemetry_event(
        make_telemetry(),
        services,
    )

    assert result["status"] == "stale"
    services.archive.archive_telemetry.assert_not_called()


def test_handles_race_when_saving_latest_status(telemetry_services):
    services = telemetry_services
    services.repository.get_latest_status.return_value = None
    services.repository.get_active_faults.return_value = ()
    services.archive.archive_telemetry.return_value = "archive-key"
    services.repository.save_latest_status.return_value = False

    result = process_telemetry_event(
        make_telemetry(),
        services,
    )

    assert result["status"] == "stale"
    services.repository.save_alarm_events.assert_not_called()
    services.notifier.notify.assert_not_called()


def test_uses_previously_active_faults(telemetry_services):
    services = telemetry_services
    services.repository.get_latest_status.return_value = None
    services.repository.get_active_faults.return_value = (FaultCode.HIGH_TEMPERATURE,)
    services.archive.archive_telemetry.return_value = "archive-key"
    services.repository.save_latest_status.return_value = True

    result = process_telemetry_event(
        make_telemetry(),
        services,
    )

    assert result["status"] == "processed"

    services.repository.get_active_faults.assert_called_once_with("ATM-001")

    saved_result = services.repository.save_latest_status.call_args.args[0]

    assert saved_result.detected_faults == ()


def test_stores_simulator_alarm_event(alarm_services):
    result = process_alarm_event(make_alarm(), alarm_services)

    assert result["status"] == "stored"
    assert result["atm_id"] == "ATM-001"
    assert result["fault_code"] == "HIGH_TEMPERATURE"

    alarm_services.repository.save_alarm_events.assert_called_once()
    alarm_services.repository.get_latest_status.assert_not_called()


def test_rejects_non_mapping_telemetry(telemetry_services):
    with pytest.raises(TypeError):
        process_telemetry_event([], telemetry_services)


def test_rejects_invalid_telemetry(telemetry_services):
    with pytest.raises((ValueError, TypeError)):
        process_telemetry_event(
            {"atm_id": "ATM-001"},
            telemetry_services,
        )


def test_rejects_non_mapping_alarm(alarm_services):
    with pytest.raises(TypeError):
        process_alarm_event([], alarm_services)
