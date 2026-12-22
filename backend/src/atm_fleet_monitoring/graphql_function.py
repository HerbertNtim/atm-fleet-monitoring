
import os
from typing import Any

from atm_fleet_monitoring.application.graphql_resolver import (
    resolve_graphql_field,
)
from atm_fleet_monitoring.infrastructure.dynamodb import DynamoDBRepository

_repository: DynamoDBRepository | None = None


def build_repository() -> DynamoDBRepository:
    import boto3

    latest_table_name = os.environ["ATM_LATEST_TABLE_NAME"]
    events_table_name = os.environ["ATM_EVENTS_TABLE_NAME"]

    dynamodb = boto3.resource("dynamodb")

    return DynamoDBRepository(
        latest_table=dynamodb.Table(latest_table_name),
        events_table=dynamodb.Table(events_table_name),
    )


def get_repository() -> DynamoDBRepository:
    global _repository

    if _repository is None:
        _repository = build_repository()

    return _repository


def graphql_handler(event: dict[str, Any], context: Any) -> Any:
    return resolve_graphql_field(event, get_repository())
