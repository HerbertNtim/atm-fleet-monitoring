
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenario,
    FaultScenarioManager,
    FaultScenarioType,
)


def create_scenario(
    atm_id: str,
    scenario_type: FaultScenarioType,
) -> FaultScenario:
    return FaultScenario(
        atm_id=atm_id,
        scenario_type=scenario_type,
        description=f"Simulated {scenario_type.value} condition.",
    )


def test_activate_fault_scenario():
    manager = FaultScenarioManager()
    scenario = create_scenario(
        "ATM-001",
        FaultScenarioType.HIGH_TEMPERATURE,
    )

    assert manager.activate(scenario) is True
    assert manager.get_active("ATM-001") == (scenario,)


def test_duplicate_fault_activation_is_rejected():
    manager = FaultScenarioManager()
    scenario = create_scenario(
        "ATM-001",
        FaultScenarioType.HIGH_TEMPERATURE,
    )

    assert manager.activate(scenario) is True
    assert manager.activate(scenario) is False
    assert len(manager.get_active("ATM-001")) == 1


def test_multiple_faults_can_be_active_on_one_atm():
    manager = FaultScenarioManager()

    temperature_fault = create_scenario(
        "ATM-001",
        FaultScenarioType.HIGH_TEMPERATURE,
    )
    cash_fault = create_scenario(
        "ATM-001",
        FaultScenarioType.LOW_CASH,
    )

    manager.activate(temperature_fault)
    manager.activate(cash_fault)

    assert len(manager.get_active("ATM-001")) == 2


def test_faults_are_independent_between_atms():
    manager = FaultScenarioManager()

    first_fault = create_scenario(
        "ATM-001",
        FaultScenarioType.HIGH_TEMPERATURE,
    )
    second_fault = create_scenario(
        "ATM-002",
        FaultScenarioType.HIGH_TEMPERATURE,
    )

    manager.activate(first_fault)
    manager.activate(second_fault)

    assert manager.get_active("ATM-001") == (first_fault,)
    assert manager.get_active("ATM-002") == (second_fault,)


def test_resolve_active_fault():
    manager = FaultScenarioManager()
    scenario = create_scenario(
        "ATM-001",
        FaultScenarioType.HIGH_TEMPERATURE,
    )

    manager.activate(scenario)

    assert manager.resolve(
        "ATM-001",
        FaultScenarioType.HIGH_TEMPERATURE,
    ) is True

    assert manager.get_active("ATM-001") == ()


def test_resolving_unknown_fault_returns_false():
    manager = FaultScenarioManager()

    assert manager.resolve(
        "ATM-001",
        FaultScenarioType.HIGH_TEMPERATURE,
    ) is False
