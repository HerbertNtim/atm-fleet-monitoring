from dataclasses import dataclass
from enum import StrEnum

from atm_fleet_monitoring.schemas import FaultCode


class FaultScenarioType(StrEnum):
    HIGH_TEMPERATURE = "HIGH_TEMPERATURE"
    LOW_CASH = "LOW_CASH"
    NETWORK_DISCONNECTED = "NETWORK_DISCONNECTED"
    HARDWARE_FAULT = "HARDWARE_FAULT"
    SENSOR_READING_INVALID = "SENSOR_READING_INVALID"


@dataclass(frozen=True, slots=True)
class FaultScenario:
    atm_id: str
    scenario_type: FaultScenarioType
    description: str

    @property
    def fault_code(self) -> FaultCode:
        return FaultCode(self.scenario_type.value)
