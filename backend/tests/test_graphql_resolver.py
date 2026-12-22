
from decimal import Decimal

import pytest

from atm_fleet_monitoring.application.graphql_resolver import (
    resolve_graphql_field,
)


class FakeRepository:
    def __init__(self) -> None:
        self.statuses = [
            {
                "atm_id": "ATM-001",
                "message_id": "message-001",
                "timestamp": "2026-12-21T10:00:00+00:00",
                "status": "ONLINE",
                "temperature_c": Decimal("30.5"),
                "cash_level_pct": Decimal("65.0"),
                "connectivity": "CONNECTED",
                "hardware_status": "HEALTHY",
                "detected_faults": ["LOW_CASH"],
                "data_source": "SYNTHETIC_SIMULATION",
            },
            {
                "atm_id": "ATM-002",
                "message_id": "message-002",
                "timestamp": "2026-12-21T10:00:00+00:00",
                "status": "OFFLINE",
                "temperature_c": None,
                "cash_level_pct": Decimal("40"),
                "connectivity": "DISCONNECTED",
                "hardware_status": "HEALTHY",
                "detected_faults": ["NETWORK_DISCONNECTED"],
                "data_source": "SYNTHETIC_SIMULATION",
            },
        ]

        self.events = [
            {
                "event_id": "event-001",
                "timestamp": "2026-12-21T10:00:00+00:00",
                "atm_id": "ATM-001",
                "fault_code": "LOW_CASH",
                "severity": "WARNING",
                "event_status": "ACTIVE",
                "message": "ATM cash level is low.",
                "data_source": "SYNTHETIC_SIMULATION",
            }
        ]

    def list_latest_statuses(self) -> list[dict]:
        return self.statuses

    def get_latest_status(self, atm_id: str) -> dict | None:
        return next(
            (item for item in self.statuses if item["atm_id"] == atm_id),
            None,
        )

    def list_alarm_events(self) -> list[dict]:
        return self.events

    def get_alarm_events(self, atm_id: str) -> list[dict]:
        return [
            event for event in self.events if event["atm_id"] == atm_id
        ]


class TestGraphQLResolver:
    def setup_method(self) -> None:
        self.repository = FakeRepository()

    def resolve(self, field_name: str, arguments: dict | None = None):
        return resolve_graphql_field(
            {
                "info": {"fieldName": field_name},
                "arguments": arguments or {},
            },
            self.repository,  # type: ignore[arg-type]
        )

    def test_resolves_fleet_status(self) -> None:
        result = self.resolve("fleetStatus")

        assert len(result) == 2
        assert result[0]["atmId"] == "ATM-001"
        assert result[0]["temperatureC"] == 30.5
        assert result[0]["cashLevelPct"] == 65
        assert result[0]["detectedFaults"] == ["LOW_CASH"]

    def test_resolves_individual_atm_status(self) -> None:
        result = self.resolve(
            "atmStatus",
            {"atmId": "ATM-001"},
        )

        assert result is not None
        assert result["atmId"] == "ATM-001"
        assert result["status"] == "ONLINE"

    def test_returns_none_for_unknown_atm(self) -> None:
        result = self.resolve(
            "atmStatus",
            {"atmId": "ATM-999"},
        )

        assert result is None

    def test_rejects_invalid_atm_status_argument(self) -> None:
        with pytest.raises(ValueError, match="atmId"):
            self.resolve("atmStatus", {"atmId": " "})

    def test_resolves_fleet_alarm_events(self) -> None:
        result = self.resolve("alarmEvents")

        assert len(result) == 1
        assert result[0]["eventId"] == "event-001"
        assert result[0]["faultCode"] == "LOW_CASH"

    def test_resolves_atm_alarm_events(self) -> None:
        result = self.resolve(
            "atmAlarmEvents",
            {"atmId": "ATM-001"},
        )

        assert len(result) == 1
        assert result[0]["atmId"] == "ATM-001"

    def test_returns_empty_alarm_list_for_atm_without_events(self) -> None:
        result = self.resolve(
            "atmAlarmEvents",
            {"atmId": "ATM-002"},
        )

        assert result == []

    def test_resolves_fleet_summary(self) -> None:
        result = self.resolve("fleetSummary")

        assert result["totalAtms"] == 2
        assert result["onlineAtms"] == 1
        assert result["offlineAtms"] == 1
        assert result["degradedAtms"] == 0

        assert result["faultCounts"] == [
            {
                "faultCode": "LOW_CASH",
                "atmCount": 1,
            },
            {
                "faultCode": "NETWORK_DISCONNECTED",
                "atmCount": 1,
            },
        ]

    def test_rejects_invalid_event(self) -> None:
        with pytest.raises(TypeError, match="mapping"):
            resolve_graphql_field([], self.repository)  # type: ignore[arg-type]

    def test_rejects_missing_info(self) -> None:
        with pytest.raises(ValueError, match="info"):
            resolve_graphql_field({}, self.repository)  # type: ignore[arg-type]

    def test_rejects_unsupported_field(self) -> None:
        with pytest.raises(ValueError, match="Unsupported GraphQL field"):
            self.resolve("unknownField")
