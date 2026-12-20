
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


@dataclass(frozen=True, slots=True)
class MqttConfig:
    """Configuration for a secure AWS IoT Core MQTT connection."""

    endpoint: str
    client_id: str
    certificate_path: Path
    private_key_path: Path
    ca_path: Path
    port: int = 8883
    keep_alive_secs: int = 30
    connect_timeout_secs: float = 10.0
    publish_timeout_secs: float = 10.0

    
def __post_init__(self) -> None:
    if not isinstance(self.endpoint, str) or not self.endpoint.strip():
        raise ValueError("AWS IoT endpoint cannot be empty.")

    if not isinstance(self.client_id, str) or not self.client_id.strip():
        raise ValueError("MQTT client ID cannot be empty.")

    if isinstance(self.port, bool) or not isinstance(self.port, int):
        raise TypeError("MQTT port must be an integer.")

    if not 1 <= self.port <= 65535:
        raise ValueError("MQTT port must be between 1 and 65535.")

    if isinstance(self.keep_alive_secs, bool) or not isinstance(
        self.keep_alive_secs, int
    ):
        raise TypeError("Keep-alive duration must be an integer.")

    if self.keep_alive_secs <= 0:
        raise ValueError("Keep-alive duration must be positive.")

    for name, value in (
        ("Connection timeout", self.connect_timeout_secs),
        ("Publish timeout", self.publish_timeout_secs),
    ):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value <= 0
        ):
            raise ValueError(f"{name} must be a positive finite number.")

    for name, path in (
        ("Certificate", self.certificate_path),
        ("Private key", self.private_key_path),
        ("CA certificate", self.ca_path),
    ):
        if not isinstance(path, Path):
            raise TypeError(f"{name} path must be a pathlib.Path.")

    @classmethod
    def from_env(
        cls,
        environ: Mapping[str, str] | None = None,
    ) -> "MqttConfig":
        """Create MQTT configuration from environment variables."""

        env = os.environ if environ is None else environ

        required_variables = {
            "AWS_IOT_ENDPOINT": "AWS IoT endpoint",
            "AWS_IOT_CLIENT_ID": "MQTT client ID",
            "AWS_IOT_CERTIFICATE_PATH": "device certificate path",
            "AWS_IOT_PRIVATE_KEY_PATH": "device private key path",
            "AWS_IOT_CA_PATH": "root CA certificate path",
        }

        missing = [
            variable
            for variable in required_variables
            if not env.get(variable, "").strip()
        ]

        if missing:
            raise ValueError(
                "Missing required MQTT environment variables: "
                + ", ".join(missing)
            )

        try:
            port = int(env.get("AWS_IOT_PORT", "8883"))
            keep_alive = int(env.get("AWS_IOT_KEEP_ALIVE_SECS", "30"))
            connect_timeout = float(
                env.get("AWS_IOT_CONNECT_TIMEOUT_SECS", "10")
            )
            publish_timeout = float(
                env.get("AWS_IOT_PUBLISH_TIMEOUT_SECS", "10")
            )
        except ValueError as exc:
            raise ValueError(
                "MQTT port, keep-alive, and timeout settings "
                "must contain valid numbers."
            ) from exc

        return cls(
            endpoint=env["AWS_IOT_ENDPOINT"].strip(),
            client_id=env["AWS_IOT_CLIENT_ID"].strip(),
            certificate_path=Path(
                env["AWS_IOT_CERTIFICATE_PATH"]
            ),
            private_key_path=Path(
                env["AWS_IOT_PRIVATE_KEY_PATH"]
            ),
            ca_path=Path(env["AWS_IOT_CA_PATH"]),
            port=port,
            keep_alive_secs=keep_alive,
            connect_timeout_secs=connect_timeout,
            publish_timeout_secs=publish_timeout,
        )

    def validate_certificate_files(self) -> None:
        """Check that all required certificate files exist."""

        certificate_files = (
            ("Device certificate", self.certificate_path),
            ("Private key", self.private_key_path),
            ("Root CA certificate", self.ca_path),
        )

        for name, path in certificate_files:
            if not path.is_file():
                raise FileNotFoundError(
                    f"{name} file was not found: {path}"
                )
