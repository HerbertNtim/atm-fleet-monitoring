
from decimal import Decimal

from atm_fleet_monitoring.application.dashboard import (
    get_alarm_events,
    get_atm_alarm_events,
    get_atm_status,
    get_fleet_status,
    get_fleet_summary,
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

    def list_latest_statuses(self):
        return self.statuses

    def get_latest_status(self, atm_id):
        return next(
            (item for item in self.statuses if item["atm_id"] == atm_id),
            None,
        )

    def list_alarm_events(self):
        return self.events

    def get_alarm_events(self, atm_id):
        return [
            event for event in self.events if event["atm_id"] == atm_id
        ]


def test_get_fleet_status() -> None:
    result = get_fleet_status(FakeRepository())

    assert len(result) == 2
    assert result[0]["atmId"] == "ATM-001"
    assert result[0]["temperatureC"] == 30.5
    assert result[0]["cashLevelPct"] == 65


def test_get_atm_status() -> None:
    result = get_atm_status(FakeRepository(), "ATM-001")

    assert result is not None
    assert result["atmId"] == "ATM-001"
    assert result["status"] == "ONLINE"


def test_get_atm_status_returns_none_for_unknown_atm() -> None:
    result = get_atm_status(FakeRepository(), "ATM-999")

    assert result is None


def test_get_atm_status_rejects_invalid_atm_id() -> None:
    import pytest

    with pytest.raises(ValueError, match="atmId"):
        get_atm_status(FakeRepository(), " ")


def test_get_alarm_events() -> None:
    result = get_alarm_events(FakeRepository())

    assert len(result) == 1
    assert result[0]["eventId"] == "event-001"


def test_get_atm_alarm_events() -> None:
    result = get_atm_alarm_events(FakeRepository(), "ATM-001")

    assert len(result) == 1
    assert result[0]["atmId"] == "ATM-001"


def test_get_fleet_summary() -> None:
    result = get_fleet_summary(FakeRepository())

    assert result["totalAtms"] == 2
    assert result["onlineAtms"] == 1
    assert result["offlineAtms"] == 1
    assert result["degradedAtms"] == 0
    assert result["faultCounts"] == [
        {"faultCode": "LOW_CASH", "atmCount": 1},
        {"faultCode": "NETWORK_DISCONNECTED", "atmCount": 1},
    ]
