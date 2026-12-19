
from datetime import datetime

from atm_fleet_monitoring.schemas import AlarmEvent, FaultCode, TelemetryMessage
from atm_fleet_monitoring.simulator.alarms import AlarmEventManager
from atm_fleet_monitoring.simulator.fleet import AtmFleetGenerator
from atm_fleet_monitoring.simulator.scenarios import FaultScenarioManager


class AtmFleetMonitor:
    """Coordinate fleet telemetry generation and alarm processing."""

    def __init__(
        self,
        fleet_generator: AtmFleetGenerator,
        scenario_manager: FaultScenarioManager,
        alarm_manager: AlarmEventManager,
    ) -> None:
        self._fleet_generator = fleet_generator
        self._scenario_manager = scenario_manager
        self._alarm_manager = alarm_manager

    def collect(
        self,
        timestamp: datetime | None = None,
    ) -> tuple[tuple[TelemetryMessage, ...], tuple[AlarmEvent, ...]]:
        """Collect fleet telemetry and process alarm events."""

        telemetry_messages = self._fleet_generator.generate(
            timestamp=timestamp
        )
        alarm_events: list[AlarmEvent] = []

        for telemetry in telemetry_messages:
            active_scenarios = self._scenario_manager.get_active(
                telemetry.atm_id
            )
            active_faults = {
                FaultCode(scenario.scenario_type.value)
                for scenario in active_scenarios
            }
            new_events = self._alarm_manager.process(
                atm_id=telemetry.atm_id,
                active_faults=active_faults,
                timestamp=timestamp,
            )
            alarm_events.extend(new_events)

        return telemetry_messages, tuple(alarm_events)
