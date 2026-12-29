
import json
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest
from awscrt import mqtt

from atm_fleet_monitoring.mqtt.config import MqttConfig
from atm_fleet_monitoring.mqtt.publisher import MqttPublisher
from atm_fleet_monitoring.schemas import (
    AlarmEvent,
    AtmStatus,
    Connectivity,
    EventStatus,
    FaultCode,
    HardwareStatus,
    Severity,
    TelemetryMessage,
)


@pytest.fixture
def mqtt_config(tmp_path):
    certificate = tmp_path / "device.pem.crt"
    private_key = tmp_path / "private.pem.key"
    ca_certificate = tmp_path / "AmazonRootCA1.pem"

    certificate.write_text("test certificate", encoding="utf-8")
    private_key.write_text("test private key", encoding="utf-8")
    ca_certificate.write_text("test CA certificate", encoding="utf-8")

    return MqttConfig(
        endpoint="example-ats.iot.us-east-1.amazonaws.com",
        client_id="atm-fleet-test-client",
        certificate_path=certificate,
        private_key_path=private_key,
        ca_path=ca_certificate,
    )


@pytest.fixture
def publisher(mqtt_config):
    return MqttPublisher(mqtt_config)


@pytest.fixture
def telemetry_message():
    return TelemetryMessage(
        message_id="msg-001",
        timestamp=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=32.5,
        cash_level_pct=75.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
    )


@pytest.fixture
def alarm_event():
    return AlarmEvent(
        event_id="event-001",
        timestamp=datetime(2026, 12, 1, 10, 5, tzinfo=UTC),
        atm_id="ATM-001",
        fault_code=FaultCode.HIGH_TEMPERATURE,
        severity=Severity.WARNING,
        event_status=EventStatus.ACTIVE,
        message="ATM temperature exceeded the demonstration threshold.",
    )


@pytest.fixture
def mock_connection():
    connection = MagicMock()

    connection.connect.return_value.result.return_value = None
    connection.disconnect.return_value.result.return_value = None

    publish_future = MagicMock()
    publish_future.result.return_value = None
    connection.publish.return_value = (publish_future, 1)

    return connection


class TestMqttPublisherConnection:
    @patch("atm_fleet_monitoring.mqtt.publisher.mqtt_connection_builder.mtls_from_path")
    def test_connect_establishes_secure_connection(
        self,
        mock_builder,
        publisher,
        mqtt_config,
        mock_connection,
    ):
        mock_builder.return_value = mock_connection

        publisher.connect()

        mock_builder.assert_called_once_with(
            endpoint=mqtt_config.endpoint,
            cert_filepath=str(mqtt_config.certificate_path),
            pri_key_filepath=str(mqtt_config.private_key_path),
            ca_filepath=str(mqtt_config.ca_path),
            client_id=mqtt_config.client_id,
            clean_session=True,
            keep_alive_secs=mqtt_config.keep_alive_secs,
            port=mqtt_config.port,
        )

        mock_connection.connect.assert_called_once()
        mock_connection.connect.return_value.result.assert_called_once_with(
            timeout=mqtt_config.connect_timeout_secs
        )

        assert publisher.is_connected is True

    @patch("atm_fleet_monitoring.mqtt.publisher.mqtt_connection_builder.mtls_from_path")
    def test_connect_does_not_create_duplicate_connection(
        self,
        mock_builder,
        publisher,
        mock_connection,
    ):
        mock_builder.return_value = mock_connection

        publisher.connect()
        publisher.connect()

        mock_builder.assert_called_once()
        assert publisher.is_connected is True

    @patch("atm_fleet_monitoring.mqtt.publisher.mqtt_connection_builder.mtls_from_path")
    def test_connect_resets_state_after_failure(
        self,
        mock_builder,
        publisher,
        mock_connection,
    ):
        mock_connection.connect.return_value.result.side_effect = TimeoutError(
            "Connection timed out"
        )
        mock_builder.return_value = mock_connection

        with pytest.raises(TimeoutError, match="Connection timed out"):
            publisher.connect()

        assert publisher.is_connected is False
        assert publisher._connection is None

    @patch("atm_fleet_monitoring.mqtt.publisher.mqtt_connection_builder.mtls_from_path")
    def test_connect_does_not_build_connection_when_certificates_are_missing(
        self,
        mock_builder,
        mqtt_config,
    ):
        mqtt_config.certificate_path.unlink()
        publisher = MqttPublisher(mqtt_config)

        with pytest.raises(FileNotFoundError):
            publisher.connect()

        mock_builder.assert_not_called()
        assert publisher.is_connected is False


class TestMqttPublisherPublishing:
    def test_publish_telemetry_uses_correct_topic_and_payload(
        self,
        publisher,
        mock_connection,
        telemetry_message,
    ):
        publisher._connection = mock_connection
        publisher._connected = True

        publisher.publish_telemetry(telemetry_message)

        mock_connection.publish.assert_called_once()

        call_kwargs = mock_connection.publish.call_args.kwargs

        assert call_kwargs["topic"] == "atm/ATM-001/telemetry"
        assert call_kwargs["qos"] == mqtt.QoS.AT_LEAST_ONCE
        assert json.loads(call_kwargs["payload"]) == telemetry_message.to_dict()

    def test_publish_alarm_uses_correct_topic_and_payload(
        self,
        publisher,
        mock_connection,
        alarm_event,
    ):
        publisher._connection = mock_connection
        publisher._connected = True

        publisher.publish_alarm(alarm_event)

        mock_connection.publish.assert_called_once()

        call_kwargs = mock_connection.publish.call_args.kwargs

        assert call_kwargs["topic"] == "atm/ATM-001/alarms"
        assert call_kwargs["qos"] == mqtt.QoS.AT_LEAST_ONCE
        assert json.loads(call_kwargs["payload"]) == alarm_event.to_dict()

    def test_publish_uses_configured_timeout(
        self,
        publisher,
        mock_connection,
        telemetry_message,
        mqtt_config,
    ):
        publisher._connection = mock_connection
        publisher._connected = True

        publisher.publish_telemetry(telemetry_message)

        publish_future = mock_connection.publish.return_value[0]

        publish_future.result.assert_called_once_with(
            timeout=mqtt_config.publish_timeout_secs
        )

    def test_publish_telemetry_rejects_invalid_message(
        self,
        publisher,
    ):
        with pytest.raises(TypeError, match="Expected a TelemetryMessage"):
            publisher.publish_telemetry({"atm_id": "ATM-001"})

    def test_publish_alarm_rejects_invalid_event(
        self,
        publisher,
    ):
        with pytest.raises(TypeError, match="Expected an AlarmEvent"):
            publisher.publish_alarm({"atm_id": "ATM-001"})

    def test_publish_rejects_disconnected_publisher(
        self,
        publisher,
        telemetry_message,
    ):
        with pytest.raises(
            RuntimeError,
            match="MQTT publisher is not connected",
        ):
            publisher.publish_telemetry(telemetry_message)

    def test_publish_propagates_acknowledgement_failure(
        self,
        publisher,
        mock_connection,
        telemetry_message,
    ):
        publisher._connection = mock_connection
        publisher._connected = True

        publish_future = mock_connection.publish.return_value[0]
        publish_future.result.side_effect = TimeoutError(
            "Publish acknowledgement timed out"
        )

        with pytest.raises(
            TimeoutError,
            match="Publish acknowledgement timed out",
        ):
            publisher.publish_telemetry(telemetry_message)


class TestMqttPublisherDisconnection:
    def test_close_disconnects_and_resets_state(
        self,
        publisher,
        mock_connection,
        mqtt_config,
    ):
        publisher._connection = mock_connection
        publisher._connected = True

        publisher.close()

        mock_connection.disconnect.assert_called_once()
        mock_connection.disconnect.return_value.result.assert_called_once_with(
            timeout=mqtt_config.connect_timeout_secs
        )

        assert publisher.is_connected is False
        assert publisher._connection is None

    def test_close_resets_state_when_disconnect_fails(
        self,
        publisher,
        mock_connection,
    ):
        publisher._connection = mock_connection
        publisher._connected = True

        mock_connection.disconnect.return_value.result.side_effect = TimeoutError(
            "Disconnect timed out"
        )

        with pytest.raises(TimeoutError, match="Disconnect timed out"):
            publisher.close()

        assert publisher.is_connected is False
        assert publisher._connection is None

    def test_close_does_nothing_when_already_disconnected(
        self,
        publisher,
    ):
        publisher.close()

        assert publisher.is_connected is False
        assert publisher._connection is None

    @patch("atm_fleet_monitoring.mqtt.publisher.mqtt_connection_builder.mtls_from_path")
    def test_context_manager_connects_and_disconnects(
        self,
        mock_builder,
        publisher,
        mock_connection,
    ):
        mock_builder.return_value = mock_connection

        with publisher as active_publisher:
            assert active_publisher is publisher
            assert publisher.is_connected is True

        mock_connection.connect.assert_called_once()
        mock_connection.disconnect.assert_called_once()
        assert publisher.is_connected is False

    @patch("atm_fleet_monitoring.mqtt.publisher.mqtt_connection_builder.mtls_from_path")
    def test_context_manager_closes_after_exception(
        self,
        mock_builder,
        publisher,
        mock_connection,
    ):
        mock_builder.return_value = mock_connection

        with pytest.raises(ValueError, match="simulated failure"):
            with publisher:
                raise ValueError("simulated failure")

        mock_connection.disconnect.assert_called_once()
        assert publisher.is_connected is False
