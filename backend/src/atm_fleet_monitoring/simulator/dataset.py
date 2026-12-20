from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from atm_fleet_monitoring.schemas import AlarmEvent, TelemetryMessage
from atm_fleet_monitoring.simulator.monitor import AtmFleetMonitor
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenario,
    FaultScenarioManager,
    FaultScenarioType,
)


@dataclass(frozen=True, slots=True)
class DatasetConfig:
    """Configuration for historical telemetry generation."""

    start_time: datetime
    duration: timedelta
    interval: timedelta

    def __post_init__(self) -> None:
        if self.start_time.tzinfo is None or self.start_time.utcoffset() is None:
            raise ValueError("Dataset start_time must be timezone-aware.")

        if self.duration <= timedelta(0):
            raise ValueError("Dataset duration must be positive.")

        if self.interval <= timedelta(0):
            raise ValueError("Dataset interval must be positive.")

        if self.duration % self.interval != timedelta(0):
            raise ValueError("Dataset duration must be divisible by the interval.")


@dataclass(frozen=True, slots=True)
class ScheduledFault:
    """A fault scenario active during a specified simulation period."""

    atm_id: str
    scenario_type: FaultScenarioType
    start_at: datetime
    end_at: datetime
    description: str

    def __post_init__(self) -> None:
        if not self.atm_id.strip():
            raise ValueError("ATM ID cannot be empty.")

        if (
            self.start_at.tzinfo is None
            or self.start_at.utcoffset() is None
            or self.end_at.tzinfo is None
            or self.end_at.utcoffset() is None
        ):
            raise ValueError("Fault schedule timestamps must be timezone-aware.")

        if self.end_at <= self.start_at:
            raise ValueError("Fault end time must be after its start time.")

        if not self.description.strip():
            raise ValueError("Fault description cannot be empty.")


@dataclass(frozen=True, slots=True)
class DatasetResult:
    """Generated telemetry and alarm records."""

    telemetry: tuple[TelemetryMessage, ...]
    alarms: tuple[AlarmEvent, ...]


class AtmDatasetGenerator:
    """Generate historical telemetry and alarm records for an ATM fleet."""

    def __init__(
        self,
        monitor: AtmFleetMonitor,
        scenario_manager: FaultScenarioManager,
        atm_ids: Sequence[str],
        config: DatasetConfig,
        fault_schedule: Sequence[ScheduledFault] = (),
    ) -> None:
        if not atm_ids:
            raise ValueError("At least one ATM ID is required.")

        if len(set(atm_ids)) != len(atm_ids):
            raise ValueError("ATM IDs must be unique.")

        self._monitor = monitor
        self._scenario_manager = scenario_manager
        self._atm_ids = frozenset(atm_ids)
        self._config = config
        self._fault_schedule = tuple(fault_schedule)

        end_time = config.start_time + config.duration

        for fault in self._fault_schedule:
            if fault.atm_id not in self._atm_ids:
                raise ValueError(f"Unknown ATM ID in fault schedule: {fault.atm_id}")

            if not (config.start_time <= fault.start_at < fault.end_at < end_time):
                raise ValueError("Fault schedule must fall within the dataset period.")

            if (fault.start_at - config.start_time) % config.interval != timedelta(
                0
            ) or (fault.end_at - config.start_time) % config.interval != timedelta(0):
                raise ValueError(
                    "Fault schedule times must align with the dataset interval."
                )

        self._validate_fault_schedules()

    def _validate_fault_schedules(self) -> None:
        """Reject overlapping schedules for the same ATM and fault type."""

        for index, first in enumerate(self._fault_schedule):
            for second in self._fault_schedule[index + 1 :]:
                same_fault = (
                    first.atm_id == second.atm_id
                    and first.scenario_type == second.scenario_type
                )

                overlapping = (
                    first.start_at < second.end_at and second.start_at < first.end_at
                )

                if same_fault and overlapping:
                    raise ValueError(
                        "Overlapping schedules for the same ATM "
                        "and fault type are not allowed."
                    )

    def generate(self) -> DatasetResult:
        """Generate telemetry and alarms across the configured period."""

        telemetry_records: list[TelemetryMessage] = []
        alarm_records: list[AlarmEvent] = []

        active_schedules: set[int] = set()

        total_steps = int(self._config.duration / self._config.interval)

        for step in range(total_steps):
            timestamp = self._config.start_time + step * self._config.interval

            # Resolve faults before activating new ones.
            for index, fault in enumerate(self._fault_schedule):
                if timestamp == fault.end_at and index in active_schedules:
                    self._scenario_manager.resolve(
                        atm_id=fault.atm_id,
                        scenario_type=fault.scenario_type,
                    )
                    active_schedules.remove(index)

            # Activate faults scheduled for this timestamp.
            for index, fault in enumerate(self._fault_schedule):
                if timestamp == fault.start_at:
                    activated = self._scenario_manager.activate(
                        FaultScenario(
                            atm_id=fault.atm_id,
                            scenario_type=fault.scenario_type,
                            description=fault.description,
                        )
                    )

                    if not activated:
                        raise RuntimeError(
                            f"Could not activate {fault.scenario_type} "
                            f"for {fault.atm_id} at {timestamp}."
                        )

                    active_schedules.add(index)

            telemetry, alarms = self._monitor.collect(timestamp=timestamp)

            telemetry_records.extend(telemetry)
            alarm_records.extend(alarms)

        return DatasetResult(
            telemetry=tuple(telemetry_records),
            alarms=tuple(alarm_records),
        )
