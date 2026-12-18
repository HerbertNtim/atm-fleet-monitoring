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
