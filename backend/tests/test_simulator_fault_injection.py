
from atm_fleet_monitoring.schemas import (
    Connectivity,
    FaultCode,
    HardwareStatus,
)
from atm_fleet_monitoring.simulator.config import AtmConfig
from atm_fleet_monitoring.simulator.generator import AtmTelemetryGenerator
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenario,
    FaultScenarioManager,
    FaultScenarioType,
)


def create_scenario(scenario_type):
    return FaultScenario(
        atm_id="ATM-001",
        scenario_type=scenario_type,
        description=f"Simulated {scenario_type.value} condition.",
    )


def create_generator(manager):
    config = AtmConfig(
        atm_id="ATM-001",
        location="Kumasi Central",
        temperature_baseline_c=32.0,
        initial_cash_level_pct=85.0,
    )

    return AtmTelemetryGenerator(
        config=config,
        seed=42,
        scenario_manager=manager,
    )


def test_high_temperature_fault_injection():
    manager = FaultScenarioManager()
    manager.activate(create_scenario(FaultScenarioType.HIGH_TEMPERATURE))

    telemetry = create_generator(manager).generate()

    assert telemetry.temperature_c >= 43.0
    assert FaultCode.HIGH_TEMPERATURE in telemetry.simulated_faults


def test_low_cash_fault_injection():
    manager = FaultScenarioManager()
    manager.activate(create_scenario(FaultScenarioType.LOW_CASH))

    telemetry = create_generator(manager).generate()

    assert telemetry.cash_level_pct <= 12.0
    assert FaultCode.LOW_CASH in telemetry.simulated_faults


def test_network_fault_injection():
    manager = FaultScenarioManager()
    manager.activate(create_scenario(FaultScenarioType.NETWORK_DISCONNECTED))

    telemetry = create_generator(manager).generate()

    assert telemetry.connectivity == Connectivity.DISCONNECTED


def test_hardware_fault_injection():
    manager = FaultScenarioManager()
    manager.activate(create_scenario(FaultScenarioType.HARDWARE_FAULT))

    telemetry = create_generator(manager).generate()

    assert telemetry.hardware_status == HardwareStatus.FAULT


def test_invalid_sensor_fault_injection():
    manager = FaultScenarioManager()
    manager.activate(create_scenario(FaultScenarioType.SENSOR_READING_INVALID))

    telemetry = create_generator(manager).generate()

    assert telemetry.temperature_c is None


def test_resolved_fault_returns_to_normal_generation():
    manager = FaultScenarioManager()
    scenario = create_scenario(FaultScenarioType.NETWORK_DISCONNECTED)

    manager.activate(scenario)
    generator = create_generator(manager)

    assert generator.generate().connectivity == Connectivity.DISCONNECTED

    manager.resolve("ATM-001", FaultScenarioType.NETWORK_DISCONNECTED)

    assert generator.generate().connectivity == Connectivity.CONNECTED
