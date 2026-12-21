import random
from collections.abc import Sequence
from datetime import datetime

from atm_fleet_monitoring.schemas import TelemetryMessage
from atm_fleet_monitoring.simulator.config import AtmConfig
from atm_fleet_monitoring.simulator.generator import AtmTelemetryGenerator
from atm_fleet_monitoring.simulator.scenarios import FaultScenarioManager


class AtmFleetGenerator:
    """Generate telemetry for a fleet of virtual ATMs."""

    def __init__(
        self,
        configs: Sequence[AtmConfig],
        seed: int | None = None,
        scenario_manager: FaultScenarioManager | None = None,
    ) -> None:
        if not configs:
            raise ValueError("The ATM fleet must contain at least one ATM.")

        if len({config.atm_id for config in configs}) != len(configs):
            raise ValueError("ATM IDs in the fleet must be unique.")

        self._scenario_manager = scenario_manager
        self._generators = tuple(
            AtmTelemetryGenerator(
                config=config,
                seed=(
                    random.Random(seed + index).randint(0, 2**32 - 1)
                    if seed is not None
                    else None
                ),
                scenario_manager=scenario_manager,
            )
            for index, config in enumerate(configs)
        )

    def generate(
    self,
    timestamp: datetime | None = None,
    ) -> tuple[TelemetryMessage, ...]:
        """Generate one telemetry message for every ATM in the fleet."""
        return tuple(
            generator.generate(timestamp=timestamp)
            for generator in self._generators
        )
