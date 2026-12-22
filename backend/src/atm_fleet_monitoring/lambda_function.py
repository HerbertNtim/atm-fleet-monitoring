
import os
from typing import Any

from atm_fleet_monitoring.application.handlers import (
    AlarmApplicationServices,
    TelemetryApplicationServices,
    process_alarm_event,
    process_telemetry_event,
)
from atm_fleet_monitoring.infrastructure.dynamodb import DynamoDBRepository
from atm_fleet_monitoring.infrastructure.s3 import S3TelemetryArchive
from atm_fleet_monitoring.infrastructure.sns import SnsAlarmNotifier
from atm_fleet_monitoring.processing.message_processor import MessageProcessor

_telemetry_services: TelemetryApplicationServices | None = None
_alarm_services: AlarmApplicationServices | None = None


def build_telemetry_services() -> TelemetryApplicationServices:
    """Create dependencies required by the telemetry Lambda."""
    import boto3

    latest_table_name = os.environ["ATM_LATEST_TABLE_NAME"]
    events_table_name = os.environ["ATM_EVENTS_TABLE_NAME"]
    bucket_name = os.environ["ATM_TELEMETRY_BUCKET_NAME"]
    topic_arn = os.environ["ATM_ALARM_TOPIC_ARN"]

    dynamodb = boto3.resource("dynamodb")

    repository = DynamoDBRepository(
        latest_table=dynamodb.Table(latest_table_name),
        events_table=dynamodb.Table(events_table_name),
    )

    archive = S3TelemetryArchive(
        s3_client=boto3.client("s3"),
        bucket_name=bucket_name,
    )

    notifier = SnsAlarmNotifier(
        sns_client=boto3.client("sns"),
        topic_arn=topic_arn,
    )

    return TelemetryApplicationServices(
        processor=MessageProcessor(),
        repository=repository,
        archive=archive,
        notifier=notifier,
    )


def build_alarm_services() -> AlarmApplicationServices:
    """Create only the dependencies required by the alarm Lambda."""
    import boto3

    latest_table_name = os.environ["ATM_LATEST_TABLE_NAME"]
    events_table_name = os.environ["ATM_EVENTS_TABLE_NAME"]

    dynamodb = boto3.resource("dynamodb")

    repository = DynamoDBRepository(
        latest_table=dynamodb.Table(latest_table_name),
        events_table=dynamodb.Table(events_table_name),
    )

    return AlarmApplicationServices(
        processor=MessageProcessor(),
        repository=repository,
    )


def get_telemetry_services() -> TelemetryApplicationServices:
    """Reuse telemetry dependencies across Lambda invocations."""
    global _telemetry_services

    if _telemetry_services is None:
        _telemetry_services = build_telemetry_services()

    return _telemetry_services


def get_alarm_services() -> AlarmApplicationServices:
    """Reuse alarm dependencies across Lambda invocations."""
    global _alarm_services

    if _alarm_services is None:
        _alarm_services = build_alarm_services()

    return _alarm_services


def telemetry_handler(
    event: dict[str, Any],
    context: Any,
) -> dict[str, Any]:
    """AWS Lambda entry point for telemetry messages."""
    return process_telemetry_event(event, get_telemetry_services())


def alarm_handler(
    event: dict[str, Any],
    context: Any,
) -> dict[str, Any]:
    """AWS Lambda entry point for simulator alarm messages."""
    return process_alarm_event(event, get_alarm_services())
