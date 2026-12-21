
import json
from typing import Any

from awscrt import mqtt
from awsiot import mqtt_connection_builder

from atm_fleet_monitoring.mqtt.config import MqttConfig
from atm_fleet_monitoring.schemas import AlarmEvent, TelemetryMessage


class MqttPublisher:
    """Publish simulated ATM messages to AWS IoT Core over MQTT/TLS."""

    def __init__(self, config: MqttConfig) -> None:
        self._config = config
        self._connection: Any | None = None
        self._connected = False

    @property
    def is_connected(self) -> bool:
        """Return whether the publisher considers itself connected."""
        return self._connected

    def connect(self) -> None:
        """Establish a secure MQTT connection to AWS IoT Core."""

        if self._connected:
            return

        self._config.validate_certificate_files()

        self._connection = None
        self._connected = False

        try:
            connection = mqtt_connection_builder.mtls_from_path(
                endpoint=self._config.endpoint,
                cert_filepath=str(self._config.certificate_path),
                pri_key_filepath=str(self._config.private_key_path),
                ca_filepath=str(self._config.ca_path),
                client_id=self._config.client_id,
                clean_session=True,
                keep_alive_secs=self._config.keep_alive_secs,
                port=self._config.port,
            )

            connection.connect().result(
                timeout=self._config.connect_timeout_secs
            )

        except Exception:
            self._connection = None
            self._connected = False
            raise

        self._connection = connection
        self._connected = True

    def publish_telemetry(self, message: TelemetryMessage) -> None:
        """Publish one ATM telemetry message."""

        if not isinstance(message, TelemetryMessage):
            raise TypeError("Expected a TelemetryMessage instance.")

        topic = f"atm/{message.atm_id}/telemetry"
        self._publish(topic, message.to_dict())

    def publish_alarm(self, event: AlarmEvent) -> None:
        """Publish one ATM alarm event."""

        if not isinstance(event, AlarmEvent):
            raise TypeError("Expected an AlarmEvent instance.")

        topic = f"atm/{event.atm_id}/alarms"
        self._publish(topic, event.to_dict())

    def _publish(self, topic: str, payload: dict[str, Any]) -> None:
        """Publish a JSON payload and wait for its acknowledgement."""

        if not self._connected or self._connection is None:
            raise RuntimeError(
                "MQTT publisher is not connected. Call connect() first."
            )

        encoded_payload = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
        )

        self._connection.publish(
            topic=topic,
            payload=encoded_payload,
            qos=mqtt.QoS.AT_LEAST_ONCE,
        ).result(timeout=self._config.publish_timeout_secs)

    def close(self) -> None:
        """Disconnect cleanly from AWS IoT Core."""

        if not self._connected or self._connection is None:
            self._connection = None
            self._connected = False
            return

        connection = self._connection

        try:
            connection.disconnect().result(
                timeout=self._config.connect_timeout_secs
            )
        finally:
            self._connection = None
            self._connected = False

    def __enter__(self) -> "MqttPublisher":
        self.connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: Any,
    ) -> None:
        self.close()
