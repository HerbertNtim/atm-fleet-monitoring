import random
from datetime import UTC, datetime
from uuid import uuid4

from atm_fleet_monitoring.schemas import (
    AtmStatus,
    Connectivity,
    FaultCode,
    HardwareStatus,
    TelemetryMessage,
)
from atm_fleet_monitoring.simulator.config import AtmConfig
from atm_fleet_monitoring.simulator.scenarios import (
    FaultScenarioManager,
    FaultScenarioType,
)


class AtmTelemetryGenerator:
    """Generate telemetry using the ATM's current active scenarios."""

    def __init__(
        self,
        config: AtmConfig,
        seed: int | None = None,
        scenario_manager: FaultScenarioManager | None = None,
    ) -> None:
        self.config = config
        self._rng = random.Random(seed)
        self._scenario_manager = scenario_manager

        self._temperature_c = config.temperature_baseline_c
        self._cash_level_pct = config.initial_cash_level_pct

    def generate(self, timestamp: datetime | None = None) -> TelemetryMessage:
        """Generate telemetry using the ATM's current active scenarios."""

        active_scenarios = (
            self._scenario_manager.get_active(self.config.atm_id)
            if self._scenario_manager
            else ()
        )

        active_faults = {scenario.scenario_type for scenario in active_scenarios}

        # Generate normal operating readings.
        temperature_change = self._rng.uniform(-0.5, 0.5)
        self._temperature_c += temperature_change

        self._temperature_c = max(
            25.0,
            min(40.0, self._temperature_c),
        )

        cash_consumed = self._rng.uniform(0.0, 0.5)
        self._cash_level_pct = max(
            0.0,
            self._cash_level_pct - cash_consumed,
        )

        temperature_c = round(self._temperature_c, 1)
        cash_level_pct = round(self._cash_level_pct, 1)

        connectivity = Connectivity.CONNECTED
        hardware_status = HardwareStatus.HEALTHY
        status = AtmStatus.ONLINE

        # Apply injected fault conditions.
        if FaultScenarioType.HIGH_TEMPERATURE in active_faults:
            temperature_c = 44.0

        if FaultScenarioType.LOW_CASH in active_faults:
            cash_level_pct = 10.0

        if FaultScenarioType.NETWORK_DISCONNECTED in active_faults:
            connectivity = Connectivity.DISCONNECTED
            status = AtmStatus.OFFLINE

        if FaultScenarioType.HARDWARE_FAULT in active_faults:
            hardware_status = HardwareStatus.FAULT
            if status != AtmStatus.OFFLINE:
                status = AtmStatus.DEGRADED

        if FaultScenarioType.SENSOR_READING_INVALID in active_faults:
            temperature_c = None
            if status == AtmStatus.ONLINE:
                status = AtmStatus.DEGRADED

        simulated_faults = tuple(
            FaultCode(scenario_type.value)
            for scenario_type in sorted(active_faults, key=lambda item: item.value)
        )

        return TelemetryMessage(
            message_id=str(uuid4()),
            timestamp= timestamp or datetime.now(UTC),
            atm_id=self.config.atm_id,
            status=status,
            temperature_c=temperature_c,
            cash_level_pct=cash_level_pct,
            connectivity=connectivity,
            hardware_status=hardware_status,
            simulated_faults=simulated_faults,
        )
