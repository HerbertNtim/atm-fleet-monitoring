
from datetime import UTC, datetime, timedelta
from pathlib import Path

from atm_fleet_monitoring.simulator.alarms import AlarmEventManager
from atm_fleet_monitoring.simulator.config import generate_fleet
from atm_fleet_monitoring.simulator.dataset import (
    AtmDatasetGenerator,
    DatasetConfig,
    ScheduledFault,
)
from atm_fleet_monitoring.simulator.export import export_dataset
from atm_fleet_monitoring.simulator.fleet import AtmFleetGenerator
from atm_fleet_monitoring.simulator.monitor import AtmFleetMonitor
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenarioManager,
    FaultScenarioType,
)


def main() -> None:
    """Generate and export the historical ATM fleet dataset."""

    # 1. Configure the virtual ATM fleet.
    atm_configs = generate_fleet(size=20, seed=42)
    atm_ids = [config.atm_id for config in atm_configs]

    # 2. Configure the historical dataset period.
    start_time = datetime(2026, 12, 1, 0, 0, tzinfo=UTC)

    dataset_config = DatasetConfig(
        start_time=start_time,
        duration=timedelta(days=7),
        interval=timedelta(minutes=5),
    )

    # 3. Create shared simulation managers.
    scenario_manager = FaultScenarioManager()
    alarm_manager = AlarmEventManager()

    # 4. Create the fleet generator.
    fleet_generator = AtmFleetGenerator(
        configs=atm_configs,
        seed=100,
        scenario_manager=scenario_manager,
    )

    # 5. Create the fleet monitor.
    monitor = AtmFleetMonitor(
        fleet_generator=fleet_generator,
        scenario_manager=scenario_manager,
        alarm_manager=alarm_manager,
    )

    # 6. Define scheduled fault scenarios.
    fault_schedule = [
        ScheduledFault(
            atm_id="ATM-001",
            scenario_type=FaultScenarioType.HIGH_TEMPERATURE,
            start_at=start_time + timedelta(hours=6),
            end_at=start_time + timedelta(hours=8),
            description="Simulated ATM overheating condition.",
        ),
        ScheduledFault(
            atm_id="ATM-002",
            scenario_type=FaultScenarioType.LOW_CASH,
            start_at=start_time + timedelta(hours=12),
            end_at=start_time + timedelta(hours=16),
            description="Simulated ATM low cash condition.",
        ),
        ScheduledFault(
            atm_id="ATM-003",
            scenario_type=FaultScenarioType.NETWORK_DISCONNECTED,
            start_at=start_time + timedelta(days=1, hours=4),
            end_at=start_time + timedelta(days=1, hours=5),
            description="Simulated ATM network disconnection.",
        ),
        ScheduledFault(
            atm_id="ATM-004",
            scenario_type=FaultScenarioType.HARDWARE_FAULT,
            start_at=start_time + timedelta(days=2, hours=8),
            end_at=start_time + timedelta(days=2, hours=10),
            description="Simulated ATM hardware malfunction.",
        ),
        ScheduledFault(
            atm_id="ATM-005",
            scenario_type=FaultScenarioType.SENSOR_READING_INVALID,
            start_at=start_time + timedelta(days=3, hours=2),
            end_at=start_time + timedelta(days=3, hours=3),
            description="Simulated invalid temperature sensor reading.",
        ),
    ]

    # 7. Generate the historical dataset.
    dataset_generator = AtmDatasetGenerator(
        monitor=monitor,
        scenario_manager=scenario_manager,
        atm_ids=atm_ids,
        config=dataset_config,
        fault_schedule=fault_schedule,
    )

    print("Generating historical ATM fleet dataset...")

    dataset = dataset_generator.generate()

    # 8. Export the generated records.
    project_root = Path(__file__).resolve().parents[3]
    output_dir = project_root / "data"

    exported_files = export_dataset(
        dataset=dataset,
        output_dir=output_dir,
        formats=("csv", "json"),
    )

    # 9. Display generation summary.
    print("\nDataset generation completed.")
    print(f"Virtual ATMs: {len(atm_configs)}")
    print(f"Dataset start: {dataset_config.start_time.isoformat()}")
    print(
        f"Dataset end: "
        f"{dataset_config.start_time + dataset_config.duration}"
    )
    print(f"Collection interval: {dataset_config.interval}")
    print(f"Telemetry records: {len(dataset.telemetry)}")
    print(f"Alarm events: {len(dataset.alarms)}")

    print("\nExported files:")

    for name, file_path in exported_files.items():
        print(f"{name}: {file_path}")


if __name__ == "__main__":
    main()
