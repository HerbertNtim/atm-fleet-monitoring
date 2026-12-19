from datetime import UTC, datetime
from uuid import uuid4

from atm_fleet_monitoring.schemas import (
    AlarmEvent,
    EventStatus,
    FaultCode,
    Severity,
)

FAULT_SEVERITY: dict[FaultCode, Severity] = {
    FaultCode.HIGH_TEMPERATURE: Severity.WARNING,
    FaultCode.LOW_CASH: Severity.WARNING,
    FaultCode.NETWORK_DISCONNECTED: Severity.CRITICAL,
    FaultCode.HARDWARE_FAULT: Severity.CRITICAL,
    FaultCode.SENSOR_READING_INVALID: Severity.WARNING,
}


class AlarmEventManager:
    """Generate alarm events when ATM fault states change."""

    def __init__(self) -> None:
        self._active_faults: dict[str, set[FaultCode]] = {}

    def process(
        self,
        atm_id: str,
        active_faults: set[FaultCode],
        timestamp: datetime | None = None,
    ) -> tuple[AlarmEvent, ...]:
        """Generate alarm events for newly activated and resolved faults."""

        previous_faults = self._active_faults.get(atm_id, set())

        activated_faults = active_faults - previous_faults
        resolved_faults = previous_faults - active_faults

        events: list[AlarmEvent] = []

        for fault_code in sorted(activated_faults, key=lambda fault: fault.value):
            events.append(
                self._create_event(
                    atm_id=atm_id,
                    fault_code=fault_code,
                    event_status=EventStatus.ACTIVE,
                    timestamp=timestamp,
                )
            )

        for fault_code in sorted(resolved_faults, key=lambda fault: fault.value):
            events.append(
                self._create_event(
                    atm_id=atm_id,
                    fault_code=fault_code,
                    event_status=EventStatus.RESOLVED,
                    timestamp=timestamp
                )
            )

        if active_faults:
            self._active_faults[atm_id] = set(active_faults)
        else:
            self._active_faults.pop(atm_id, None)

        return tuple(events)

    @staticmethod
    def _create_event(
        atm_id: str,
        fault_code: FaultCode,
        event_status: EventStatus,
        timestamp: datetime | None = None,
    ) -> AlarmEvent:
        """Create an alarm event for a fault state transition."""

        descriptions = {
            FaultCode.HIGH_TEMPERATURE: "ATM temperature is above the threshold.",
            FaultCode.LOW_CASH: "ATM cash level is below the threshold.",
            FaultCode.NETWORK_DISCONNECTED: "ATM network connectivity is lost.",
            FaultCode.HARDWARE_FAULT: "ATM hardware fault detected.",
            FaultCode.SENSOR_READING_INVALID: "ATM sensor reading is invalid.",
        }

        return AlarmEvent(
            event_id=str(uuid4()),
            timestamp=timestamp if timestamp is not None else datetime.now(UTC),
            atm_id=atm_id,
            fault_code=fault_code,
            severity=FAULT_SEVERITY[fault_code],
            event_status=event_status,
            message=descriptions[fault_code],
        )
