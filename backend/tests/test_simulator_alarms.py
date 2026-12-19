
import pytest

from atm_fleet_monitoring.schemas import (
    EventStatus,
    FaultCode,
    Severity,
)
from atm_fleet_monitoring.simulator.alarms import (
    FAULT_SEVERITY,
    AlarmEventManager,
)


def test_new_fault_generates_active_alarm():
    manager = AlarmEventManager()

    events = manager.process("ATM-001", {FaultCode.HIGH_TEMPERATURE})

    assert len(events) == 1
    assert events[0].atm_id == "ATM-001"
    assert events[0].fault_code == FaultCode.HIGH_TEMPERATURE
    assert events[0].event_status == EventStatus.ACTIVE
    assert events[0].severity == Severity.WARNING


def test_unchanged_fault_does_not_generate_duplicate_alarm():
    manager = AlarmEventManager()
    active_faults = {FaultCode.HIGH_TEMPERATURE}

    first_events = manager.process("ATM-001", active_faults)
    second_events = manager.process("ATM-001", active_faults)

    assert len(first_events) == 1
    assert second_events == ()


def test_resolved_fault_generates_resolved_alarm():
    manager = AlarmEventManager()

    manager.process("ATM-001", {FaultCode.HIGH_TEMPERATURE})
    events = manager.process("ATM-001", set())

    assert len(events) == 1
    assert events[0].fault_code == FaultCode.HIGH_TEMPERATURE
    assert events[0].event_status == EventStatus.RESOLVED
    assert events[0].severity == Severity.WARNING


def test_reactivated_fault_generates_new_alarm():
    manager = AlarmEventManager()

    first_events = manager.process("ATM-001", {FaultCode.HIGH_TEMPERATURE})
    manager.process("ATM-001", set())
    reactivated_events = manager.process(
        "ATM-001",
        {FaultCode.HIGH_TEMPERATURE},
    )

    assert len(reactivated_events) == 1
    assert reactivated_events[0].event_status == EventStatus.ACTIVE
    assert reactivated_events[0].event_id != first_events[0].event_id


def test_multiple_faults_generate_separate_alarm_events():
    manager = AlarmEventManager()

    active_faults = {
        FaultCode.HIGH_TEMPERATURE,
        FaultCode.HARDWARE_FAULT,
    }

    events = manager.process("ATM-001", active_faults)

    assert len(events) == 2
    assert {event.fault_code for event in events} == active_faults
    assert all(event.event_status == EventStatus.ACTIVE for event in events)


def test_atms_maintain_independent_alarm_states():
    manager = AlarmEventManager()

    atm_001_events = manager.process(
        "ATM-001",
        {FaultCode.HIGH_TEMPERATURE},
    )
    atm_002_events = manager.process("ATM-002", set())

    assert len(atm_001_events) == 1
    assert atm_002_events == ()

    resolved_events = manager.process("ATM-002", set())
    assert resolved_events == ()


@pytest.mark.parametrize(
    ("fault_code", "expected_severity"),
    [
        (FaultCode.HIGH_TEMPERATURE, Severity.WARNING),
        (FaultCode.LOW_CASH, Severity.WARNING),
        (FaultCode.NETWORK_DISCONNECTED, Severity.CRITICAL),
        (FaultCode.HARDWARE_FAULT, Severity.CRITICAL),
        (FaultCode.SENSOR_READING_INVALID, Severity.WARNING),
    ],
)
def test_fault_has_correct_severity(fault_code, expected_severity):
    manager = AlarmEventManager()

    events = manager.process("ATM-001", {fault_code})

    assert events[0].severity == expected_severity
    assert FAULT_SEVERITY[fault_code] == expected_severity


def test_no_faults_generate_no_alarm_events():
    manager = AlarmEventManager()

    events = manager.process("ATM-001", set())

    assert events == ()
