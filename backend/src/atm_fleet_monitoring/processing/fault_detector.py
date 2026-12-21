
from atm_fleet_monitoring.schemas import (
    Connectivity,
    FaultCode,
    HardwareStatus,
    TelemetryMessage,
)

HIGH_TEMPERATURE_THRESHOLD_C = 43.0
LOW_CASH_THRESHOLD_PCT = 12.0


class FaultDetector:
    """Detect ATM faults using validated telemetry values."""

    def detect(
        self,
        telemetry: TelemetryMessage,
    ) -> tuple[FaultCode, ...]:
        if not isinstance(telemetry, TelemetryMessage):
            raise TypeError("telemetry must be a TelemetryMessage instance")

        detected: list[FaultCode] = []

        if telemetry.temperature_c is None:
            detected.append(FaultCode.SENSOR_READING_INVALID)
        elif telemetry.temperature_c >= HIGH_TEMPERATURE_THRESHOLD_C:
            detected.append(FaultCode.HIGH_TEMPERATURE)

        if telemetry.cash_level_pct <= LOW_CASH_THRESHOLD_PCT:
            detected.append(FaultCode.LOW_CASH)

        if telemetry.connectivity is Connectivity.DISCONNECTED:
            detected.append(FaultCode.NETWORK_DISCONNECTED)

        if telemetry.hardware_status is HardwareStatus.FAULT:
            detected.append(FaultCode.HARDWARE_FAULT)

        return tuple(detected)
