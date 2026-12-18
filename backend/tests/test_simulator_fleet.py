from atm_fleet_monitoring.schemas import (
    FaultCode,
    TelemetryMessage,
)
from atm_fleet_monitoring.simulator.config import generate_fleet
from atm_fleet_monitoring.simulator.fleet import AtmFleetGenerator
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenario,
    FaultScenarioManager,
    FaultScenarioType,
)


def test_fleet_generates_one_message_per_atm():
    configs = generate_fleet(size=5, seed=42)
    fleet = AtmFleetGenerator(configs, seed=100)

    messages = fleet.generate()

    assert len(messages) == 5
    assert all(isinstance(message, TelemetryMessage) for message in messages)


def test_fleet_generates_unique_atm_ids():
    configs = generate_fleet(size=5, seed=42)
    fleet = AtmFleetGenerator(configs, seed=100)

    messages = fleet.generate()
    atm_ids = [message.atm_id for message in messages]

    assert len(atm_ids) == len(set(atm_ids))
    assert set(atm_ids) == {config.atm_id for config in configs}


def test_fleet_maintains_independent_atm_state():
    configs = generate_fleet(size=2, seed=42)
    fleet = AtmFleetGenerator(configs, seed=100)

    first_cycle = fleet.generate()
    second_cycle = fleet.generate()

    assert first_cycle[0].atm_id != first_cycle[1].atm_id
    assert first_cycle[0].temperature_c != second_cycle[0].temperature_c
    assert first_cycle[1].temperature_c != second_cycle[1].temperature_c


def test_shared_scenario_manager_affects_only_target_atm():
    configs = generate_fleet(size=2, seed=42)
    scenario_manager = FaultScenarioManager()
    fleet = AtmFleetGenerator(
        configs,
        seed=100,
        scenario_manager=scenario_manager,
    )

    target_atm_id = configs[0].atm_id
    scenario_manager.activate(
        FaultScenario(
            atm_id=target_atm_id,
            scenario_type=FaultScenarioType.HIGH_TEMPERATURE,
            description="Simulated high temperature",
        )
    )

    messages = fleet.generate()
    messages_by_atm = {message.atm_id: message for message in messages}

    assert messages_by_atm[target_atm_id].temperature_c == 44.0

    other_atm_id = configs[1].atm_id
    assert messages_by_atm[other_atm_id].temperature_c != 44.0
    assert FaultCode.HIGH_TEMPERATURE in (
        messages_by_atm[target_atm_id].simulated_faults
    )
    assert FaultCode.HIGH_TEMPERATURE not in (
        messages_by_atm[other_atm_id].simulated_faults
    )


def test_fleet_generation_is_reproducible_with_same_seed():
    configs = generate_fleet(size=3, seed=42)
    first_fleet = AtmFleetGenerator(configs, seed=100)
    second_fleet = AtmFleetGenerator(configs, seed=100)

    first_messages = first_fleet.generate()
    second_messages = second_fleet.generate()

    for first, second in zip(first_messages, second_messages):
        assert first.atm_id == second.atm_id
        assert first.temperature_c == second.temperature_c
        assert first.cash_level_pct == second.cash_level_pct
        assert first.status == second.status
        assert first.connectivity == second.connectivity
        assert first.hardware_status == second.hardware_status


def test_fleet_rejects_empty_configuration():
    try:
        AtmFleetGenerator([])
    except ValueError as error:
        assert str(error) == "The ATM fleet must contain at least one ATM."
    else:
        raise AssertionError("Expected ValueError for an empty fleet.")


def test_fleet_rejects_duplicate_atm_ids():
    configs = generate_fleet(size=1, seed=42)

    duplicate_configs = [configs[0], configs[0]]

    try:
        AtmFleetGenerator(duplicate_configs)
    except ValueError as error:
        assert str(error) == "ATM IDs in the fleet must be unique."
    else:
        raise AssertionError("Expected ValueError for duplicate ATM IDs.")
