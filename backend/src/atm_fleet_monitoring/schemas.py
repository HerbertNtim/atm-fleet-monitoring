
import math
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any


def _serialize_timestamp(timestamp: datetime) -> str:
    """Convert a timezone-aware datetime to a UTC ISO 8601 string."""
    return timestamp.astimezone(UTC).isoformat().replace("+00:00", "Z")


class AtmStatus(StrEnum):
    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    DEGRADED = "DEGRADED"


class Connectivity(StrEnum):
    CONNECTED = "CONNECTED"
    DISCONNECTED = "DISCONNECTED"


class HardwareStatus(StrEnum):
    HEALTHY = "HEALTHY"
    FAULT = "FAULT"


class FaultCode(StrEnum):
    HIGH_TEMPERATURE = "HIGH_TEMPERATURE"
    LOW_CASH = "LOW_CASH"
    NETWORK_DISCONNECTED = "NETWORK_DISCONNECTED"
    HARDWARE_FAULT = "HARDWARE_FAULT"
    SENSOR_READING_INVALID = "SENSOR_READING_INVALID"


class Severity(StrEnum):
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class EventStatus(StrEnum):
    ACTIVE = "ACTIVE"
    RESOLVED = "RESOLVED"


@dataclass(frozen=True, slots=True)
class TelemetryMessage:
    message_id: str
    timestamp: datetime
    atm_id: str
    status: AtmStatus
    temperature_c: float | None
    cash_level_pct: float
    connectivity: Connectivity
    hardware_status: HardwareStatus
    simulated_faults: tuple[FaultCode, ...] = ()
    schema_version: str = "1.0"
    data_source: str = "SYNTHETIC_SIMULATION"

    def __post_init__(self) -> None:
        if not isinstance(self.message_id, str) or not self.message_id.strip():
            raise ValueError("message_id cannot be empty")

        if not isinstance(self.atm_id, str) or not self.atm_id.strip():
            raise ValueError("atm_id cannot be empty")

        if not isinstance(self.timestamp, datetime):
            raise ValueError("timestamp must be a datetime")

        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("timestamp must include timezone information")

        if not isinstance(self.status, AtmStatus):
            raise ValueError("Invalid ATM status")

        if not isinstance(self.connectivity, Connectivity):
            raise ValueError("Invalid connectivity status")

        if not isinstance(self.hardware_status, HardwareStatus):
            raise ValueError("Invalid hardware status")

        if not isinstance(self.simulated_faults, tuple) or not all(
            isinstance(code, FaultCode) for code in self.simulated_faults
        ):
            raise ValueError("Invalid simulated fault code")

        if self.temperature_c is not None:
            if isinstance(self.temperature_c, bool) or not isinstance(
                self.temperature_c, (int, float)
            ):
                raise ValueError("temperature_c must be a number or None")

            if not math.isfinite(self.temperature_c):
                raise ValueError("temperature_c must be finite")

        if isinstance(self.cash_level_pct, bool) or not isinstance(
            self.cash_level_pct, (int, float)
        ):
            raise ValueError("cash_level_pct must be a number")

        if not math.isfinite(self.cash_level_pct):
            raise ValueError("cash_level_pct must be finite")

        if not 0 <= self.cash_level_pct <= 100:
            raise ValueError("cash_level_pct must be between 0 and 100")

        if self.schema_version != "1.0":
            raise ValueError("Unsupported schema version")

        if self.data_source != "SYNTHETIC_SIMULATION":
            raise ValueError("Unexpected data source")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TelemetryMessage":
        if not isinstance(data, dict):
            raise ValueError("Telemetry data must be a dictionary")

        try:
            raw_timestamp = data["timestamp"]

            if not isinstance(raw_timestamp, str):
                raise ValueError("timestamp must be a string")

            timestamp = datetime.fromisoformat(
                raw_timestamp.replace("Z", "+00:00")
            )

            temperature = data["temperature_c"]

            if temperature is not None and (
                isinstance(temperature, bool)
                or not isinstance(temperature, (int, float))
            ):
                raise ValueError("temperature_c must be a number or None")

            cash_level = data["cash_level_pct"]

            if isinstance(cash_level, bool) or not isinstance(
                cash_level, (int, float)
            ):
                raise ValueError("cash_level_pct must be a number")

            return cls(
                message_id=data["message_id"],
                timestamp=timestamp,
                atm_id=data["atm_id"],
                status=AtmStatus(data["status"]),
                temperature_c=temperature,
                cash_level_pct=cash_level,
                connectivity=Connectivity(data["connectivity"]),
                hardware_status=HardwareStatus(data["hardware_status"]),
                simulated_faults=tuple(
                    FaultCode(code) for code in data.get("simulated_faults", [])
                ),
                schema_version=data.get("schema_version", "1.0"),
                data_source=data.get("data_source", "SYNTHETIC_SIMULATION"),
            )
        except KeyError as exc:
            raise ValueError(f"Missing required field: {exc.args[0]}") from exc
        except (TypeError, AttributeError) as exc:
            raise ValueError("Invalid telemetry field type") from exc

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "message_id": self.message_id,
            "timestamp": _serialize_timestamp(self.timestamp),
            "atm_id": self.atm_id,
            "status": self.status.value,
            "temperature_c": self.temperature_c,
            "cash_level_pct": self.cash_level_pct,
            "connectivity": self.connectivity.value,
            "hardware_status": self.hardware_status.value,
            "simulated_faults": [
                fault.value for fault in self.simulated_faults
            ],
            "data_source": self.data_source,
        }


@dataclass(frozen=True, slots=True)
class AlarmEvent:
    event_id: str
    timestamp: datetime
    atm_id: str
    fault_code: FaultCode
    severity: Severity
    event_status: EventStatus
    message: str
    schema_version: str = "1.0"
    data_source: str = "SYNTHETIC_SIMULATION"

    def __post_init__(self) -> None:
        if not isinstance(self.event_id, str) or not self.event_id.strip():
            raise ValueError("event_id cannot be empty")

        if not isinstance(self.atm_id, str) or not self.atm_id.strip():
            raise ValueError("atm_id cannot be empty")

        if not isinstance(self.timestamp, datetime):
            raise ValueError("timestamp must be a datetime")

        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("timestamp must include timezone information")

        if not isinstance(self.fault_code, FaultCode):
            raise ValueError("Invalid fault code")

        if not isinstance(self.severity, Severity):
            raise ValueError("Invalid alarm severity")

        if not isinstance(self.event_status, EventStatus):
            raise ValueError("Invalid event status")

        if not isinstance(self.message, str) or not self.message.strip():
            raise ValueError("message cannot be empty")

        if self.schema_version != "1.0":
            raise ValueError("Unsupported schema version")

        if self.data_source != "SYNTHETIC_SIMULATION":
            raise ValueError("Unexpected data source")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AlarmEvent":
        if not isinstance(data, dict):
            raise ValueError("Alarm data must be a dictionary")

        try:
            raw_timestamp = data["timestamp"]

            if not isinstance(raw_timestamp, str):
                raise ValueError("timestamp must be a string")

            timestamp = datetime.fromisoformat(
                raw_timestamp.replace("Z", "+00:00")
            )

            return cls(
                event_id=data["event_id"],
                timestamp=timestamp,
                atm_id=data["atm_id"],
                fault_code=FaultCode(data["fault_code"]),
                severity=Severity(data["severity"]),
                event_status=EventStatus(data["event_status"]),
                message=data["message"],
                schema_version=data.get("schema_version", "1.0"),
                data_source=data.get("data_source", "SYNTHETIC_SIMULATION"),
            )
        except KeyError as exc:
            raise ValueError(f"Missing required field: {exc.args[0]}") from exc
        except (TypeError, AttributeError) as exc:
            raise ValueError("Invalid alarm field type") from exc

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "event_id": self.event_id,
            "timestamp": _serialize_timestamp(self.timestamp),
            "atm_id": self.atm_id,
            "fault_code": self.fault_code.value,
            "severity": self.severity.value,
            "event_status": self.event_status.value,
            "message": self.message,
            "data_source": self.data_source,
        }
