
import json
from unittest.mock import patch

import pytest

from atm_fleet_monitoring import api_function


class FakeRepository:
    def list_latest_statuses(self):
        return [
            {
                "atm_id": "ATM-001",
                "message_id": "message-001",
                "timestamp": "2026-12-21T10:00:00+00:00",
                "status": "ONLINE",
                "temperature_c": 30,
                "cash_level_pct": 65,
                "connectivity": "CONNECTED",
                "hardware_status": "HEALTHY",
                "detected_faults": [],
                "data_source": "SYNTHETIC_SIMULATION",
            }
        ]

    def get_latest_status(self, atm_id):
        if atm_id == "ATM-001":
            return {
                "atm_id": "ATM-001",
                "message_id": "message-001",
                "timestamp": "2026-12-21T10:00:00+00:00",
                "status": "ONLINE",
                "temperature_c": 30,
                "cash_level_pct": 65,
                "connectivity": "CONNECTED",
                "hardware_status": "HEALTHY",
                "detected_faults": [],
                "data_source": "SYNTHETIC_SIMULATION",
            }

        return None

    def list_alarm_events(self):
        return []

    def get_alarm_events(self, atm_id):
        return []


@pytest.fixture
def fake_repository():
    return FakeRepository()


@pytest.fixture
def invoke_api(fake_repository):
    with patch.object(
        api_function,
        "get_repository",
        return_value=fake_repository,
    ):
        yield lambda event: api_function.api_handler(event, None)


def make_event(
    resource: str,
    *,
    method: str = "GET",
    path_parameters: dict | None = None,
) -> dict:
    return {
        "httpMethod": method,
        "resource": resource,
        "pathParameters": path_parameters or {},
    }


def parse_body(response: dict) -> dict | list:
    return json.loads(response["body"])


def test_get_fleet_status(invoke_api):
    response = invoke_api(make_event("/fleet/status"))

    assert response["statusCode"] == 200

    body = parse_body(response)

    assert len(body) == 1
    assert body[0]["atmId"] == "ATM-001"


def test_get_fleet_summary(invoke_api):
    response = invoke_api(make_event("/fleet/summary"))

    assert response["statusCode"] == 200

    body = parse_body(response)

    assert body["totalAtms"] == 1
    assert body["onlineAtms"] == 1


def test_get_atm_status(invoke_api):
    response = invoke_api(
        make_event(
            "/atms/{atmId}",
            path_parameters={"atmId": "ATM-001"},
        )
    )

    assert response["statusCode"] == 200
    assert parse_body(response)["atmId"] == "ATM-001"


def test_get_unknown_atm_returns_404(invoke_api):
    response = invoke_api(
        make_event(
            "/atms/{atmId}",
            path_parameters={"atmId": "ATM-999"},
        )
    )

    assert response["statusCode"] == 404
    assert parse_body(response)["message"] == "ATM not found"


def test_get_atm_status_without_id_returns_400(invoke_api):
    response = invoke_api(make_event("/atms/{atmId}"))

    assert response["statusCode"] == 400


def test_get_alarm_events(invoke_api):
    response = invoke_api(make_event("/alarms"))

    assert response["statusCode"] == 200
    assert parse_body(response) == []


def test_get_atm_alarm_events(invoke_api):
    response = invoke_api(
        make_event(
            "/atms/{atmId}/alarms",
            path_parameters={"atmId": "ATM-001"},
        )
    )

    assert response["statusCode"] == 200
    assert parse_body(response) == []


def test_unsupported_method_returns_405(invoke_api):
    response = invoke_api(
        make_event("/fleet/status", method="POST")
    )

    assert response["statusCode"] == 405


def test_unknown_resource_returns_404(invoke_api):
    response = invoke_api(make_event("/unknown"))

    assert response["statusCode"] == 404


def test_invalid_event_returns_400():
    response = api_function.api_handler([], None)

    assert response["statusCode"] == 400


def test_repository_failure_returns_500():
    with patch.object(
        api_function,
        "get_repository",
        side_effect=RuntimeError("Database unavailable"),
    ):
        response = api_function.api_handler(
            make_event("/fleet/status"),
            None,
        )

    assert response["statusCode"] == 500
    assert parse_body(response)["message"] == "Internal server error"
