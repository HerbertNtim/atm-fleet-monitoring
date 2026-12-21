
import math
from pathlib import Path

import pytest

from atm_fleet_monitoring.mqtt.config import MqttConfig


@pytest.fixture
def certificate_paths(tmp_path: Path) -> tuple[Path, Path, Path]:
    return (
        tmp_path / "device.pem.crt",
        tmp_path / "private.pem.key",
        tmp_path / "AmazonRootCA1.pem",
    )


@pytest.fixture
def valid_config(certificate_paths: tuple[Path, Path, Path]) -> MqttConfig:
    certificate, private_key, ca = certificate_paths

    return MqttConfig(
        endpoint="example-ats.iot.us-east-1.amazonaws.com",
        client_id="atm-simulator",
        certificate_path=certificate,
        private_key_path=private_key,
        ca_path=ca,
    )


@pytest.fixture
def valid_environment(
    certificate_paths: tuple[Path, Path, Path],
) -> dict[str, str]:
    certificate, private_key, ca = certificate_paths

    return {
        "AWS_IOT_ENDPOINT": "example-ats.iot.us-east-1.amazonaws.com",
        "AWS_IOT_CLIENT_ID": "atm-simulator",
        "AWS_IOT_CERTIFICATE_PATH": str(certificate),
        "AWS_IOT_PRIVATE_KEY_PATH": str(private_key),
        "AWS_IOT_CA_PATH": str(ca),
    }


class TestMqttConfig:
    def test_accepts_valid_configuration(
        self,
        valid_config: MqttConfig,
    ) -> None:
        assert valid_config.endpoint
        assert valid_config.client_id
        assert valid_config.port == 8883
        assert valid_config.keep_alive_secs == 30

    def test_uses_expected_default_values(
        self,
        valid_config: MqttConfig,
    ) -> None:
        assert valid_config.connect_timeout_secs == 10.0
        assert valid_config.publish_timeout_secs == 10.0

    @pytest.mark.parametrize(
        ("field", "value", "message"),
        [
            ("endpoint", "", "endpoint cannot be empty"),
            ("endpoint", "   ", "endpoint cannot be empty"),
            ("client_id", "", "client ID cannot be empty"),
            ("client_id", "   ", "client ID cannot be empty"),
        ],
    )
    def test_rejects_empty_required_strings(
        self,
        certificate_paths: tuple[Path, Path, Path],
        field: str,
        value: str,
        message: str,
    ) -> None:
        certificate, private_key, ca = certificate_paths

        arguments = {
            "endpoint": "example-ats.iot.us-east-1.amazonaws.com",
            "client_id": "atm-simulator",
            "certificate_path": certificate,
            "private_key_path": private_key,
            "ca_path": ca,
        }
        arguments[field] = value

        with pytest.raises(ValueError, match=message):
            MqttConfig(**arguments)

    @pytest.mark.parametrize("port", [0, -1, 65536])
    def test_rejects_out_of_range_ports(
        self,
        certificate_paths: tuple[Path, Path, Path],
        port: int,
    ) -> None:
        certificate, private_key, ca = certificate_paths

        with pytest.raises(ValueError, match="between 1 and 65535"):
            MqttConfig(
                endpoint="example.com",
                client_id="atm-simulator",
                certificate_path=certificate,
                private_key_path=private_key,
                ca_path=ca,
                port=port,
            )

    @pytest.mark.parametrize("port", [True, 8883.0, "8883"])
    def test_rejects_non_integer_ports(
        self,
        certificate_paths: tuple[Path, Path, Path],
        port: object,
    ) -> None:
        certificate, private_key, ca = certificate_paths

        with pytest.raises(TypeError, match="port must be an integer"):
            MqttConfig(
                endpoint="example.com",
                client_id="atm-simulator",
                certificate_path=certificate,
                private_key_path=private_key,
                ca_path=ca,
                port=port,  # type: ignore[arg-type]
            )

    @pytest.mark.parametrize("keep_alive", [0, -1])
    def test_rejects_non_positive_keep_alive(
        self,
        certificate_paths: tuple[Path, Path, Path],
        keep_alive: int,
    ) -> None:
        certificate, private_key, ca = certificate_paths

        with pytest.raises(
            ValueError,
            match="Keep-alive duration must be positive",
        ):
            MqttConfig(
                endpoint="example.com",
                client_id="atm-simulator",
                certificate_path=certificate,
                private_key_path=private_key,
                ca_path=ca,
                keep_alive_secs=keep_alive,
            )

    @pytest.mark.parametrize("keep_alive", [True, 30.0, "30"])
    def test_rejects_non_integer_keep_alive(
        self,
        certificate_paths: tuple[Path, Path, Path],
        keep_alive: object,
    ) -> None:
        certificate, private_key, ca = certificate_paths

        with pytest.raises(
            TypeError,
            match="Keep-alive duration must be an integer",
        ):
            MqttConfig(
                endpoint="example.com",
                client_id="atm-simulator",
                certificate_path=certificate,
                private_key_path=private_key,
                ca_path=ca,
                keep_alive_secs=keep_alive,  # type: ignore[arg-type]
            )

    @pytest.mark.parametrize(
        "timeout",
        [0, -1, float("inf"), float("-inf"), float("nan"), True],
    )
    def test_rejects_invalid_connection_timeout(
        self,
        certificate_paths: tuple[Path, Path, Path],
        timeout: float,
    ) -> None:
        certificate, private_key, ca = certificate_paths

        with pytest.raises(
            ValueError,
            match="Connection timeout must be a positive finite number",
        ):
            MqttConfig(
                endpoint="example.com",
                client_id="atm-simulator",
                certificate_path=certificate,
                private_key_path=private_key,
                ca_path=ca,
                connect_timeout_secs=timeout,
            )

    @pytest.mark.parametrize(
        "timeout",
        [0, -1, float("inf"), float("-inf"), float("nan"), True],
    )
    def test_rejects_invalid_publish_timeout(
        self,
        certificate_paths: tuple[Path, Path, Path],
        timeout: float,
    ) -> None:
        certificate, private_key, ca = certificate_paths

        with pytest.raises(
            ValueError,
            match="Publish timeout must be a positive finite number",
        ):
            MqttConfig(
                endpoint="example.com",
                client_id="atm-simulator",
                certificate_path=certificate,
                private_key_path=private_key,
                ca_path=ca,
                publish_timeout_secs=timeout,
            )

    @pytest.mark.parametrize(
        "field",
        ["certificate_path", "private_key_path", "ca_path"],
    )
    def test_rejects_string_certificate_paths(
        self,
        certificate_paths: tuple[Path, Path, Path],
        field: str,
    ) -> None:
        certificate, private_key, ca = certificate_paths

        arguments = {
            "endpoint": "example.com",
            "client_id": "atm-simulator",
            "certificate_path": certificate,
            "private_key_path": private_key,
            "ca_path": ca,
        }
        arguments[field] = "certificate.pem"

        with pytest.raises(TypeError, match="path must be a pathlib.Path"):
            MqttConfig(**arguments)


class TestMqttConfigFromEnvironment:
    def test_loads_required_environment_variables(
        self,
        valid_environment: dict[str, str],
    ) -> None:
        config = MqttConfig.from_env(valid_environment)

        assert config.endpoint == valid_environment["AWS_IOT_ENDPOINT"]
        assert config.client_id == "atm-simulator"
        assert config.certificate_path == Path(
            valid_environment["AWS_IOT_CERTIFICATE_PATH"]
        )

    def test_uses_default_optional_values(
        self,
        valid_environment: dict[str, str],
    ) -> None:
        config = MqttConfig.from_env(valid_environment)

        assert config.port == 8883
        assert config.keep_alive_secs == 30
        assert config.connect_timeout_secs == 10.0
        assert config.publish_timeout_secs == 10.0

    def test_loads_custom_optional_values(
        self,
        valid_environment: dict[str, str],
    ) -> None:
        valid_environment.update(
            {
                "AWS_IOT_PORT": "8884",
                "AWS_IOT_KEEP_ALIVE_SECS": "45",
                "AWS_IOT_CONNECT_TIMEOUT_SECS": "15",
                "AWS_IOT_PUBLISH_TIMEOUT_SECS": "20",
            }
        )

        config = MqttConfig.from_env(valid_environment)

        assert config.port == 8884
        assert config.keep_alive_secs == 45
        assert config.connect_timeout_secs == 15.0
        assert config.publish_timeout_secs == 20.0

    def test_rejects_missing_required_environment_variables(self) -> None:
        with pytest.raises(
            ValueError,
            match="Missing required MQTT environment variables",
        ):
            MqttConfig.from_env({})

    def test_reports_missing_environment_variable_names(self) -> None:
        with pytest.raises(ValueError) as exc_info:
            MqttConfig.from_env({})

        message = str(exc_info.value)

        assert "AWS_IOT_ENDPOINT" in message
        assert "AWS_IOT_CLIENT_ID" in message
        assert "AWS_IOT_CERTIFICATE_PATH" in message
        assert "AWS_IOT_PRIVATE_KEY_PATH" in message
        assert "AWS_IOT_CA_PATH" in message

    def test_rejects_invalid_numeric_environment_values(
        self,
        valid_environment: dict[str, str],
    ) -> None:
        valid_environment["AWS_IOT_PORT"] = "invalid"

        with pytest.raises(
            ValueError,
            match="must contain valid numbers",
        ):
            MqttConfig.from_env(valid_environment)

    def test_validates_numeric_ranges_after_loading(
        self,
        valid_environment: dict[str, str],
    ) -> None:
        valid_environment["AWS_IOT_PORT"] = "70000"

        with pytest.raises(ValueError, match="between 1 and 65535"):
            MqttConfig.from_env(valid_environment)

    def test_strips_endpoint_and_client_id_whitespace(
        self,
        valid_environment: dict[str, str],
    ) -> None:
        valid_environment["AWS_IOT_ENDPOINT"] = " example.com "
        valid_environment["AWS_IOT_CLIENT_ID"] = " atm-simulator "

        config = MqttConfig.from_env(valid_environment)

        assert config.endpoint == "example.com"
        assert config.client_id == "atm-simulator"


class TestCertificateFileValidation:
    def test_accepts_existing_certificate_files(
        self,
        valid_config: MqttConfig,
    ) -> None:
        for path in (
            valid_config.certificate_path,
            valid_config.private_key_path,
            valid_config.ca_path,
        ):
            path.write_text("simulated certificate content", encoding="utf-8")

        valid_config.validate_certificate_files()

    @pytest.mark.parametrize(
        "missing_index",
        [0, 1, 2],
    )
    def test_rejects_missing_certificate_files(
        self,
        certificate_paths: tuple[Path, Path, Path],
        missing_index: int,
    ) -> None:
        for index, path in enumerate(certificate_paths):
            if index != missing_index:
                path.write_text("test content", encoding="utf-8")

        config = MqttConfig(
            endpoint="example.com",
            client_id="atm-simulator",
            certificate_path=certificate_paths[0],
            private_key_path=certificate_paths[1],
            ca_path=certificate_paths[2],
        )

        with pytest.raises(FileNotFoundError):
            config.validate_certificate_files()
