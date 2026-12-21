import os
from typing import Any

from atm_fleet_monitoring.application.handlers import (
    ApplicationServices,
    process_alarm_event,
    process_telemetry_event,
)
from atm_fleet_monitoring.infrastructure.dynamodb import DynamoDBRepository
from atm_fleet_monitoring.infrastructure.s3 import S3TelemetryArchive
from atm_fleet_monitoring.infrastructure.sns import SnsAlarmNotifier
from atm_fleet_monitoring.processing.message_processor import MessageProcessor

_services: ApplicationServices | None = None


def build_services() -> ApplicationServices:
    """Create AWS-backed application dependencies."""
    import boto3

    latest_table_name = os.environ["ATM_LATEST_TABLE_NAME"]
    events_table_name = os.environ["ATM_EVENTS_TABLE_NAME"]
    bucket_name = os.environ["ATM_TELEMETRY_BUCKET_NAME"]
    topic_arn = os.environ["ATM_ALARM_TOPIC_ARN"]

    dynamodb = boto3.resource("dynamodb")
    s3_client = boto3.client("s3")
    sns_client = boto3.client("sns")

    repository = DynamoDBRepository(
        latest_table=dynamodb.Table(latest_table_name),
        events_table=dynamodb.Table(events_table_name),
    )

    archive = S3TelemetryArchive(
        s3_client=s3_client,
        bucket_name=bucket_name,
    )

    notifier = SnsAlarmNotifier(
        sns_client=sns_client,
        topic_arn=topic_arn,
    )

    return ApplicationServices(
        processor=MessageProcessor(),
        repository=repository,
        archive=archive,
        notifier=notifier,
    )


def get_services() -> ApplicationServices:
    """Reuse AWS clients across Lambda invocations where possible."""
    global _services

    if _services is None:
        _services = build_services()

    return _services


def telemetry_handler(
    event: dict[str, Any],
    context: Any,
) -> dict[str, Any]:
    """AWS Lambda entry point for telemetry messages."""
    return process_telemetry_event(event, get_services())


def alarm_handler(
    event: dict[str, Any],
    context: Any,
) -> dict[str, Any]:
    """AWS Lambda entry point for simulator alarm messages."""
    return process_alarm_event(event, get_services())
