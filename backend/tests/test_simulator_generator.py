from atm_fleet_monitoring.schemas import (
    AtmStatus,
    Connectivity,
    HardwareStatus,
)
from atm_fleet_monitoring.simulator.config import AtmConfig
from atm_fleet_monitoring.simulator.generator import AtmTelemetryGenerator


def create_test_atm():
    return AtmConfig(
        atm_id="ATM-001",
        location="Kumasi Central",
        temperature_baseline_c=32.0,
        initial_cash_level_pct=85.0,
    )


def test_generator_creates_valid_telemetry():
    generator = AtmTelemetryGenerator(create_test_atm())

    telemetry = generator.generate()

    assert telemetry.atm_id == "ATM-001"
    assert telemetry.status == AtmStatus.ONLINE
    assert telemetry.connectivity == Connectivity.CONNECTED
    assert telemetry.hardware_status == HardwareStatus.HEALTHY


def test_generator_creates_unique_message_ids():
    generator = AtmTelemetryGenerator(create_test_atm())

    first = generator.generate()
    second = generator.generate()

    assert first.message_id != second.message_id


def test_temperature_stays_within_normal_generation_bounds():
    generator = AtmTelemetryGenerator(create_test_atm(), seed=42)

    readings = [generator.generate() for _ in range(100)]

    assert all(25.0 <= reading.temperature_c <= 40.0 for reading in readings)


def test_cash_level_never_increases_during_normal_operation():
    generator = AtmTelemetryGenerator(create_test_atm(), seed=42)

    readings = [generator.generate() for _ in range(100)]

    cash_levels = [reading.cash_level_pct for reading in readings]

    assert all(later <= earlier for earlier, later in zip(cash_levels, cash_levels[1:]))


def test_generator_uses_timezone_aware_timestamps():
    generator = AtmTelemetryGenerator(create_test_atm())

    telemetry = generator.generate()

    assert telemetry.timestamp.tzinfo is not None
    assert telemetry.timestamp.utcoffset().total_seconds() == 0


def test_generator_is_reproducible_with_same_seed():
    first = AtmTelemetryGenerator(create_test_atm(), seed=42)
    second = AtmTelemetryGenerator(create_test_atm(), seed=42)

    first_reading = first.generate()
    second_reading = second.generate()

    assert first_reading.temperature_c == second_reading.temperature_c
    assert first_reading.cash_level_pct == second_reading.cash_level_pct
