from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import pytest

from atm_fleet_monitoring.simulator.dataset import (
    AtmDatasetGenerator,
    DatasetConfig,
    ScheduledFault,
)
from atm_fleet_monitoring.simulator.monitor import AtmFleetMonitor
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenario,
    FaultScenarioManager,
    FaultScenarioType,
)

START_TIME = datetime(2026, 12, 1, 0, 0, tzinfo=UTC)
INTERVAL = timedelta(minutes=15)
DURATION = timedelta(hours=1)

ATM_IDS = ("ATM-001", "ATM-002")


def make_config(
    start_time: datetime = START_TIME,
    duration: timedelta = DURATION,
    interval: timedelta = INTERVAL,
) -> DatasetConfig:
    return DatasetConfig(
        start_time=start_time,
        duration=duration,
        interval=interval,
    )


def make_fault(
    atm_id: str = "ATM-001",
    scenario_type: FaultScenarioType = FaultScenarioType.HIGH_TEMPERATURE,
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    description: str = "Simulated high temperature fault",
) -> ScheduledFault:
    return ScheduledFault(
        atm_id=atm_id,
        scenario_type=scenario_type,
        start_at=start_at or START_TIME + INTERVAL,
        end_at=end_at or START_TIME + INTERVAL * 3,
        description=description,
    )


def make_generator(
    fault_schedule: tuple[ScheduledFault, ...] = (),
    atm_ids: tuple[str, ...] = ATM_IDS,
    config: DatasetConfig | None = None,
) -> tuple[AtmDatasetGenerator, Mock, Mock]:
    monitor = Mock(spec=AtmFleetMonitor)
    monitor.collect.return_value = ((), ())

    scenario_manager = Mock(spec=FaultScenarioManager)
    scenario_manager.activate.return_value = True

    generator = AtmDatasetGenerator(
        monitor=monitor,
        scenario_manager=scenario_manager,
        atm_ids=atm_ids,
        config=config or make_config(),
        fault_schedule=fault_schedule,
    )

    return generator, monitor, scenario_manager


class TestDatasetConfig:
    def test_accepts_valid_configuration(self) -> None:
        config = make_config()

        assert config.start_time == START_TIME
        assert config.duration == DURATION
        assert config.interval == INTERVAL

    def test_rejects_naive_start_time(self) -> None:
        with pytest.raises(
            ValueError,
            match="timezone-aware",
        ):
            make_config(start_time=datetime(2026, 12, 1, 0, 0))

    @pytest.mark.parametrize(
        "duration",
        [
            timedelta(0),
            timedelta(seconds=-1),
        ],
    )
    def test_rejects_non_positive_duration(
        self,
        duration: timedelta,
    ) -> None:
        with pytest.raises(ValueError, match="duration must be positive"):
            make_config(duration=duration)

    @pytest.mark.parametrize(
        "interval",
        [
            timedelta(0),
            timedelta(seconds=-1),
        ],
    )
    def test_rejects_non_positive_interval(
        self,
        interval: timedelta,
    ) -> None:
        with pytest.raises(ValueError, match="interval must be positive"):
            make_config(interval=interval)

    def test_rejects_duration_not_divisible_by_interval(self) -> None:
        with pytest.raises(
            ValueError,
            match="divisible by the interval",
        ):
            make_config(
                duration=timedelta(minutes=10),
                interval=timedelta(minutes=3),
            )


class TestScheduledFault:
    def test_accepts_valid_schedule(self) -> None:
        fault = make_fault()

        assert fault.atm_id == "ATM-001"
        assert fault.scenario_type == FaultScenarioType.HIGH_TEMPERATURE

    def test_rejects_empty_atm_id(self) -> None:
        with pytest.raises(ValueError, match="ATM ID cannot be empty"):
            make_fault(atm_id="   ")

    def test_rejects_naive_start_time(self) -> None:
        with pytest.raises(
            ValueError,
            match="timestamps must be timezone-aware",
        ):
            make_fault(start_at=datetime(2026, 12, 1, 0, 15))

    def test_rejects_naive_end_time(self) -> None:
        with pytest.raises(
            ValueError,
            match="timestamps must be timezone-aware",
        ):
            make_fault(end_at=datetime(2026, 12, 1, 0, 45))

    def test_rejects_end_time_before_start_time(self) -> None:
        with pytest.raises(
            ValueError,
            match="end time must be after",
        ):
            make_fault(
                start_at=START_TIME + INTERVAL * 3,
                end_at=START_TIME + INTERVAL,
            )

    def test_rejects_equal_start_and_end_times(self) -> None:
        with pytest.raises(
            ValueError,
            match="end time must be after",
        ):
            make_fault(
                start_at=START_TIME + INTERVAL,
                end_at=START_TIME + INTERVAL,
            )

    def test_rejects_empty_description(self) -> None:
        with pytest.raises(
            ValueError,
            match="Fault description cannot be empty",
        ):
            make_fault(description="   ")


class TestAtmDatasetGeneratorValidation:
    def test_rejects_empty_atm_list(self) -> None:
        monitor = Mock(spec=AtmFleetMonitor)
        manager = Mock(spec=FaultScenarioManager)

        with pytest.raises(ValueError, match="At least one ATM ID"):
            AtmDatasetGenerator(
                monitor=monitor,
                scenario_manager=manager,
                atm_ids=(),
                config=make_config(),
            )

    def test_rejects_duplicate_atm_ids(self) -> None:
        monitor = Mock(spec=AtmFleetMonitor)
        manager = Mock(spec=FaultScenarioManager)

        with pytest.raises(ValueError, match="must be unique"):
            AtmDatasetGenerator(
                monitor=monitor,
                scenario_manager=manager,
                atm_ids=("ATM-001", "ATM-001"),
                config=make_config(),
            )

    def test_rejects_unknown_atm_in_fault_schedule(self) -> None:
        fault = make_fault(atm_id="ATM-999")

        with pytest.raises(
            ValueError,
            match="Unknown ATM ID",
        ):
            make_generator(fault_schedule=(fault,))

    def test_rejects_fault_start_before_dataset(self) -> None:
        fault = make_fault(
            start_at=START_TIME - INTERVAL,
            end_at=START_TIME + INTERVAL,
        )

        with pytest.raises(
            ValueError,
            match="must fall within the dataset period",
        ):
            make_generator(fault_schedule=(fault,))

    def test_rejects_fault_ending_at_dataset_end(self) -> None:
        fault = make_fault(
            start_at=START_TIME + INTERVAL,
            end_at=START_TIME + DURATION,
        )

        with pytest.raises(
            ValueError,
            match="must fall within the dataset period",
        ):
            make_generator(fault_schedule=(fault,))

    def test_rejects_fault_start_not_aligned_with_interval(self) -> None:
        fault = make_fault(
            start_at=START_TIME + timedelta(minutes=10),
            end_at=START_TIME + INTERVAL * 2,
        )

        with pytest.raises(
            ValueError,
            match="must align with the dataset interval",
        ):
            make_generator(fault_schedule=(fault,))

    def test_rejects_fault_end_not_aligned_with_interval(self) -> None:
        fault = make_fault(
            start_at=START_TIME + INTERVAL,
            end_at=START_TIME + timedelta(minutes=40),
        )

        with pytest.raises(
            ValueError,
            match="must align with the dataset interval",
        ):
            make_generator(fault_schedule=(fault,))

    def test_rejects_overlapping_same_fault_schedules(self) -> None:
        first = make_fault(
            start_at=START_TIME + INTERVAL,
            end_at=START_TIME + INTERVAL * 3,
        )

        second = make_fault(
            start_at=START_TIME + INTERVAL * 2,
            end_at=START_TIME + INTERVAL * 4,
        )

        config = make_config(
            duration=INTERVAL * 5,
        )

        with pytest.raises(
            ValueError,
            match="Overlapping schedules",
        ):
            make_generator(
                fault_schedule=(first, second),
                config=config,
            )

    def test_allows_adjacent_same_fault_schedules(self) -> None:
        first = make_fault(
            start_at=START_TIME,
            end_at=START_TIME + INTERVAL * 2,
        )

        second = make_fault(
            start_at=START_TIME + INTERVAL * 2,
            end_at=START_TIME + INTERVAL * 3,
        )

        generator, _, _ = make_generator(
            fault_schedule=(first, second),
        )

        assert generator is not None


class TestAtmDatasetGeneration:
    def test_generates_one_collection_per_interval(self) -> None:
        generator, monitor, _ = make_generator()

        result = generator.generate()

        assert monitor.collect.call_count == 4
        assert result.telemetry == ()
        assert result.alarms == ()

    def test_collects_using_correct_timestamps(self) -> None:
        generator, monitor, _ = make_generator()

        generator.generate()

        expected_timestamps = [
            START_TIME,
            START_TIME + INTERVAL,
            START_TIME + INTERVAL * 2,
            START_TIME + INTERVAL * 3,
        ]

        actual_timestamps = [
            entry.kwargs["timestamp"] for entry in monitor.collect.call_args_list
        ]

        assert actual_timestamps == expected_timestamps

    def test_activates_fault_at_scheduled_start(self) -> None:
        fault = make_fault()

        generator, _, scenario_manager = make_generator(
            fault_schedule=(fault,),
        )

        generator.generate()

        scenario_manager.activate.assert_called_once_with(
            FaultScenario(
                atm_id=fault.atm_id,
                scenario_type=fault.scenario_type,
                description=fault.description,
            )
        )

    def test_resolves_fault_at_scheduled_end(self) -> None:
        fault = make_fault()

        generator, _, scenario_manager = make_generator(
            fault_schedule=(fault,),
        )

        generator.generate()

        scenario_manager.resolve.assert_called_once_with(
            atm_id=fault.atm_id,
            scenario_type=fault.scenario_type,
        )

    def test_resolves_fault_before_collecting_at_end_time(self) -> None:
        fault = make_fault()

        generator, monitor, scenario_manager = make_generator(
            fault_schedule=(fault,),
        )

        generator.generate()

        end_time = fault.end_at

        calls_at_end_time = [
            call
            for call in monitor.collect.call_args_list
            if call.kwargs["timestamp"] == end_time
        ]

        assert len(calls_at_end_time) == 1
        scenario_manager.resolve.assert_called_once()

    def test_does_not_activate_fault_before_start_time(self) -> None:
        fault = make_fault()

        generator, _, scenario_manager = make_generator(
            fault_schedule=(fault,),
        )

        generator.generate()

        activation_time = fault.start_at

        collected_before_activation = [
            entry.kwargs["timestamp"]
            for entry in generator._monitor.collect.call_args_list
            if entry.kwargs["timestamp"] < activation_time
        ]

        assert len(collected_before_activation) == 1
        assert scenario_manager.activate.call_count == 1

    def test_returns_dataset_result(self) -> None:
        generator, _, _ = make_generator()

        result = generator.generate()

        assert isinstance(result.telemetry, tuple)
        assert isinstance(result.alarms, tuple)

    def test_rejects_failed_fault_activation(self) -> None:
        fault = make_fault(start_at=START_TIME)

        generator, monitor, scenario_manager = make_generator(
            fault_schedule=(fault,),
        )

        scenario_manager.activate.return_value = False

        with pytest.raises(
            RuntimeError,
            match="Could not activate",
        ):
            generator.generate()

        monitor.collect.assert_not_called()
