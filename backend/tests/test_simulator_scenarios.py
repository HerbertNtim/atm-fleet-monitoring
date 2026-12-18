import pytest

from atm_fleet_monitoring.schemas import FaultCode
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenario,
    FaultScenarioType,
)


def test_fault_scenario_creation():
    scenario = FaultScenario(
        atm_id="ATM-001",
        scenario_type=FaultScenarioType.HIGH_TEMPERATURE,
        description="ATM temperature exceeds the configured threshold.",
    )

    assert scenario.atm_id == "ATM-001"
    assert scenario.scenario_type == FaultScenarioType.HIGH_TEMPERATURE


def test_fault_scenario_maps_to_existing_fault_code():
    scenario = FaultScenario(
        atm_id="ATM-001",
        scenario_type=FaultScenarioType.NETWORK_DISCONNECTED,
        description="ATM loses network connectivity.",
    )

    assert scenario.fault_code == FaultCode.NETWORK_DISCONNECTED


def test_all_scenario_types_map_to_fault_codes():
    for scenario_type in FaultScenarioType:
        scenario = FaultScenario(
            atm_id="ATM-001",
            scenario_type=scenario_type,
            description="Test scenario.",
        )

        assert scenario.fault_code == FaultCode(scenario_type.value)


def test_invalid_scenario_type_is_rejected():
    with pytest.raises(ValueError):
        FaultScenarioType("UNKNOWN_FAULT")



class FaultScenarioManager:
    """Track active fault scenarios independently for each ATM."""

    def __init__(self) -> None:
        self._active: dict[
            str, dict[FaultScenarioType, FaultScenario]
        ] = {}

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
