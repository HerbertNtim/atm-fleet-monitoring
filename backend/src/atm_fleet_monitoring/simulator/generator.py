
import random
from datetime import UTC, datetime
from uuid import uuid4

from atm_fleet_monitoring.schemas import (
    AtmStatus,
    Connectivity,
    HardwareStatus,
    TelemetryMessage,
)
from atm_fleet_monitoring.simulator.config import AtmConfig


class AtmTelemetryGenerator:
    """Generate normal operating telemetry for one virtual ATM."""

    def __init__(
        self,
        config: AtmConfig,
        seed: int | None = None,
    ) -> None:
        self.config = config
        self._rng = random.Random(seed)

        self._temperature_c = config.temperature_baseline_c
        self._cash_level_pct = config.initial_cash_level_pct

    def generate(self) -> TelemetryMessage:
        """Generate the next normal telemetry reading."""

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

        return TelemetryMessage(
            message_id=str(uuid4()),
            timestamp=datetime.now(UTC),
            atm_id=self.config.atm_id,
            status=AtmStatus.ONLINE,
            temperature_c=round(self._temperature_c, 1),
            cash_level_pct=round(self._cash_level_pct, 1),
            connectivity=Connectivity.CONNECTED,
            hardware_status=HardwareStatus.HEALTHY,
        )
