
import random
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AtmConfig:
    atm_id: str
    location: str
    temperature_baseline_c: float
    initial_cash_level_pct: float
    firmware_version: str = "1.0.0"


LOCATIONS = (
    "Kumasi Central",
    "Accra Central",
    "Takoradi Market Circle",
    "Cape Coast Central",
    "Tamale Central",
)


def generate_fleet(
    size: int = 20,
    seed: int | None = None,
) -> tuple[AtmConfig, ...]:
    """Generate a reproducible fleet of uniquely identified virtual ATMs."""
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("Fleet size must be a positive integer.")

    rng = random.Random(seed)

    return tuple(
        AtmConfig(
            atm_id=f"ATM-{index:03d}",
            location=rng.choice(LOCATIONS),
            temperature_baseline_c=round(rng.uniform(28.0, 36.0), 1),
            initial_cash_level_pct=round(rng.uniform(50.0, 100.0), 1),
        )
        for index in range(1, size + 1)
    )
