
from atm_fleet_monitoring.schemas import (
    EventStatus,
    FaultCode,
    Severity,
)
from atm_fleet_monitoring.simulator.alarms import AlarmEventManager
from atm_fleet_monitoring.simulator.config import generate_fleet
from atm_fleet_monitoring.simulator.fleet import AtmFleetGenerator
from atm_fleet_monitoring.simulator.monitor import AtmFleetMonitor
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenario,
    FaultScenarioManager,
    FaultScenarioType,
)


def create_monitor(size=2):
    """Create a monitor with a small simulated ATM fleet."""

    configs = generate_fleet(size=size, seed=42)
    scenario_manager = FaultScenarioManager()
    alarm_manager = AlarmEventManager()

    fleet_generator = AtmFleetGenerator(
        configs=configs,
        seed=100,
        scenario_manager=scenario_manager,
    )

    monitor = AtmFleetMonitor(
        fleet_generator=fleet_generator,
        scenario_manager=scenario_manager,
        alarm_manager=alarm_manager,
    )

    return monitor, configs, scenario_manager


def test_monitor_generates_telemetry_for_every_atm():
    monitor, configs, _ = create_monitor(size=3)

    telemetry, alarms = monitor.collect()

    assert len(telemetry) == 3
    assert {message.atm_id for message in telemetry} == {
        config.atm_id for config in configs
    }
    assert alarms == ()


def test_monitor_generates_active_alarm_for_new_fault():
    monitor, configs, scenario_manager = create_monitor()

    target_atm_id = configs[0].atm_id

    scenario_manager.activate(
        FaultScenario(
            atm_id=target_atm_id,
            scenario_type=FaultScenarioType.HIGH_TEMPERATURE,
            description="Simulated high temperature",
        )
    )

    telemetry, alarms = monitor.collect()

    assert len(telemetry) == 2
    assert len(alarms) == 1
    assert alarms[0].atm_id == target_atm_id
    assert alarms[0].fault_code == FaultCode.HIGH_TEMPERATURE
    assert alarms[0].event_status == EventStatus.ACTIVE
    assert alarms[0].severity == Severity.WARNING


def test_monitor_does_not_generate_duplicate_alarms():
    monitor, configs, scenario_manager = create_monitor()

    scenario_manager.activate(
        FaultScenario(
            atm_id=configs[0].atm_id,
            scenario_type=FaultScenarioType.HARDWARE_FAULT,
            description="Simulated hardware fault",
        )
    )

    _, first_alarms = monitor.collect()
    _, second_alarms = monitor.collect()

    assert len(first_alarms) == 1
    assert second_alarms == ()


def test_monitor_generates_resolved_alarm():
    monitor, configs, scenario_manager = create_monitor()

    atm_id = configs[0].atm_id
    fault_type = FaultScenarioType.NETWORK_DISCONNECTED

    scenario_manager.activate(
        FaultScenario(
            atm_id=atm_id,
            scenario_type=fault_type,
            description="Simulated network disconnection",
        )
    )

    _, active_alarms = monitor.collect()

    scenario_manager.resolve(atm_id, fault_type)

    _, resolved_alarms = monitor.collect()

    assert len(active_alarms) == 1
    assert len(resolved_alarms) == 1
    assert active_alarms[0].event_status == EventStatus.ACTIVE
    assert resolved_alarms[0].event_status == EventStatus.RESOLVED
    assert resolved_alarms[0].fault_code == FaultCode.NETWORK_DISCONNECTED


def test_monitor_tracks_faults_independently_per_atm():
    monitor, configs, scenario_manager = create_monitor()

    atm_001 = configs[0].atm_id
    atm_002 = configs[1].atm_id

    scenario_manager.activate(
        FaultScenario(
            atm_id=atm_001,
            scenario_type=FaultScenarioType.HIGH_TEMPERATURE,
            description="High temperature on ATM-001",
        )
    )

    _, first_alarms = monitor.collect()

    scenario_manager.activate(
        FaultScenario(
            atm_id=atm_002,
            scenario_type=FaultScenarioType.LOW_CASH,
            description="Low cash on ATM-002",
        )
    )

    _, second_alarms = monitor.collect()

    assert len(first_alarms) == 1
    assert first_alarms[0].atm_id == atm_001

    assert len(second_alarms) == 1
    assert second_alarms[0].atm_id == atm_002
    assert second_alarms[0].fault_code == FaultCode.LOW_CASH


def test_monitor_generates_separate_alarms_for_multiple_faults():
    monitor, configs, scenario_manager = create_monitor()

    atm_id = configs[0].atm_id

    scenario_manager.activate(
        FaultScenario(
            atm_id=atm_id,
            scenario_type=FaultScenarioType.HIGH_TEMPERATURE,
            description="High temperature",
        )
    )

    scenario_manager.activate(
        FaultScenario(
            atm_id=atm_id,
            scenario_type=FaultScenarioType.HARDWARE_FAULT,
            description="Hardware fault",
        )
    )

    _, alarms = monitor.collect()

    assert len(alarms) == 2
    assert {event.fault_code for event in alarms} == {
        FaultCode.HIGH_TEMPERATURE,
        FaultCode.HARDWARE_FAULT,
    }


def test_monitor_returns_telemetry_without_alarms_during_normal_operation():
    monitor, _, _ = create_monitor()

    telemetry, alarms = monitor.collect()

    assert len(telemetry) == 2
    assert all(message.simulated_faults == () for message in telemetry)
    assert alarms == ()
