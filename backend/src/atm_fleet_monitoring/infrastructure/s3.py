
import json
from typing import Any

from atm_fleet_monitoring.schemas import TelemetryMessage


class S3TelemetryArchive:
    """Archive ATM telemetry messages in an S3 bucket."""

    def __init__(
        self,
        s3_client: Any,
        bucket_name: str,
    ) -> None:
        if not isinstance(bucket_name, str) or not bucket_name.strip():
            raise ValueError("bucket_name must be a non-empty string")

        self._s3_client = s3_client
        self._bucket_name = bucket_name

    def archive_telemetry(
        self,
        telemetry: TelemetryMessage,
    ) -> str:
        """Store one telemetry message and return its S3 object key."""

        if not isinstance(telemetry, TelemetryMessage):
            raise TypeError(
                "telemetry must be a TelemetryMessage instance"
            )

        timestamp = telemetry.timestamp
        key = (
            f"telemetry/{timestamp:%Y/%m/%d}/"
            f"{telemetry.atm_id}/{telemetry.message_id}.json"
        )

        body = json.dumps(
            telemetry.to_dict(),
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )

        self._s3_client.put_object(
            Bucket=self._bucket_name,
            Key=key,
            Body=body.encode("utf-8"),
            ContentType="application/json",
        )

        return key
