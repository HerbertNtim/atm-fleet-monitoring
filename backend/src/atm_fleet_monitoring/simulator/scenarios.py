from dataclasses import dataclass
from enum import StrEnum

from atm_fleet_monitoring.schemas import FaultCode


class FaultScenarioType(StrEnum):
    HIGH_TEMPERATURE = "HIGH_TEMPERATURE"
    LOW_CASH = "LOW_CASH"
    NETWORK_DISCONNECTED = "NETWORK_DISCONNECTED"
    HARDWARE_FAULT = "HARDWARE_FAULT"
    SENSOR_READING_INVALID = "SENSOR_READING_INVALID"


@dataclass(frozen=True, slots=True)
class FaultScenario:
    atm_id: str
    scenario_type: FaultScenarioType
    description: str

    @property
    def fault_code(self) -> FaultCode:
        return FaultCode(self.scenario_type.value)


class FaultScenarioManager:
    """Track active fault scenarios independently for each ATM."""

    def __init__(self) -> None:
        self._active: dict[str, dict[FaultScenarioType, FaultScenario]] = {}

    def activate(self, scenario: FaultScenario) -> bool:
        """Activate a scenario unless the same fault is already active."""
        atm_scenarios = self._active.setdefault(scenario.atm_id, {})

        if scenario.scenario_type in atm_scenarios:
            return False

        atm_scenarios[scenario.scenario_type] = scenario
        return True

    def resolve(
        self,
        atm_id: str,
        scenario_type: FaultScenarioType,
    ) -> bool:
        """Resolve an active scenario."""
        atm_scenarios = self._active.get(atm_id)

        if atm_scenarios is None or scenario_type not in atm_scenarios:
            return False

        del atm_scenarios[scenario_type]

        if not atm_scenarios:
            del self._active[atm_id]

        return True

    def get_active(self, atm_id: str) -> tuple[FaultScenario, ...]:
        """Return all active scenarios for an ATM."""
        return tuple(self._active.get(atm_id, {}).values())
