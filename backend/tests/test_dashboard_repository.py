
import pytest

from atm_fleet_monitoring.infrastructure.dynamodb import DynamoDBRepository
from atm_fleet_monitoring.schemas import FaultCode


class FakeReadTable:
    def __init__(
        self,
        *,
        scan_pages: list[dict] | None = None,
        query_pages: list[dict] | None = None,
        item: dict | None = None,
    ) -> None:
        self.scan_pages = list(scan_pages or [])
        self.query_pages = list(query_pages or [])
        self.item = item
        self.scan_calls: list[dict] = []
        self.query_calls: list[dict] = []
        self.get_calls: list[dict] = []

    def scan(self, **kwargs: dict) -> dict:
        self.scan_calls.append(kwargs)
        if not self.scan_pages:
            return {"Items": []}
        return self.scan_pages.pop(0)

    def query(self, **kwargs: dict) -> dict:
        self.query_calls.append(kwargs)
        if not self.query_pages:
            return {"Items": []}
        return self.query_pages.pop(0)

    def get_item(self, **kwargs: dict) -> dict:
        self.get_calls.append(kwargs)
        if self.item is None:
            return {}
        return {"Item": self.item}


class TestDashboardRepositoryReads:
    def setup_method(self) -> None:
        self.latest_table = FakeReadTable()
        self.events_table = FakeReadTable()

        self.repository = DynamoDBRepository(
            latest_table=self.latest_table,
            events_table=self.events_table,
        )

    def test_get_latest_status_uses_correct_table_attribute(self) -> None:
        expected = {
            "atm_id": "ATM-001",
            "status": "ONLINE",
        }
        self.latest_table.item = expected

        result = self.repository.get_latest_status("ATM-001")

        assert result == expected
        assert self.latest_table.get_calls == [
            {
                "Key": {"atm_id": "ATM-001"},
                "ConsistentRead": True,
            }
        ]

    def test_get_latest_status_returns_none_when_missing(self) -> None:
        result = self.repository.get_latest_status("ATM-001")

        assert result is None

    @pytest.mark.parametrize("atm_id", ["", " ", None, 123])
    def test_get_latest_status_rejects_invalid_atm_id(
        self,
        atm_id: object,
    ) -> None:
        with pytest.raises(ValueError, match="atm_id"):
            self.repository.get_latest_status(atm_id)  # type: ignore[arg-type]

    def test_list_latest_statuses_reads_all_pages(self) -> None:
        first_page = [
            {"atm_id": "ATM-001", "status": "ONLINE"},
            {"atm_id": "ATM-002", "status": "OFFLINE"},
        ]
        second_page = [
            {"atm_id": "ATM-003", "status": "DEGRADED"},
        ]

        self.latest_table.scan_pages = [
            {
                "Items": first_page,
                "LastEvaluatedKey": {"atm_id": "ATM-002"},
            },
            {"Items": second_page},
        ]

        result = self.repository.list_latest_statuses()

        assert result == first_page + second_page
        assert len(self.latest_table.scan_calls) == 2
        assert self.latest_table.scan_calls[0] == {}
        assert self.latest_table.scan_calls[1] == {
            "ExclusiveStartKey": {"atm_id": "ATM-002"}
        }

    def test_list_latest_statuses_handles_empty_table(self) -> None:
        self.latest_table.scan_pages = [{"Items": []}]

        result = self.repository.list_latest_statuses()

        assert result == []

    def test_get_alarm_events_reads_all_pages(self) -> None:
        first_page = [
            {"atm_id": "ATM-001", "event_key": "2026-12-21T10:00:00+00:00#1"}
        ]
        second_page = [
            {"atm_id": "ATM-001", "event_key": "2026-12-21T09:00:00+00:00#2"}
        ]

        self.events_table.query_pages = [
            {
                "Items": first_page,
                "LastEvaluatedKey": {
                    "atm_id": "ATM-001",
                    "event_key": "first",
                },
            },
            {"Items": second_page},
        ]

        result = self.repository.get_alarm_events("ATM-001")

        assert result == first_page + second_page
        assert len(self.events_table.query_calls) == 2

        first_call = self.events_table.query_calls[0]
        assert first_call["ScanIndexForward"] is False
        assert "KeyConditionExpression" in first_call

        assert self.events_table.query_calls[1]["ExclusiveStartKey"] == {
            "atm_id": "ATM-001",
            "event_key": "first",
        }

    @pytest.mark.parametrize("atm_id", ["", " ", None, 123])
    def test_get_alarm_events_rejects_invalid_atm_id(
        self,
        atm_id: object,
    ) -> None:
        with pytest.raises(ValueError, match="atm_id"):
            self.repository.get_alarm_events(atm_id)  # type: ignore[arg-type]

    def test_get_alarm_events_handles_no_events(self) -> None:
        self.events_table.query_pages = [{"Items": []}]

        result = self.repository.get_alarm_events("ATM-001")

        assert result == []

    def test_list_alarm_events_reads_all_pages_and_sorts_newest_first(
        self,
    ) -> None:
        older = {
            "atm_id": "ATM-001",
            "event_key": "2026-12-21T09:00:00+00:00#event-1",
        }
        newer = {
            "atm_id": "ATM-002",
            "event_key": "2026-12-21T10:00:00+00:00#event-2",
        }

        self.events_table.scan_pages = [
            {
                "Items": [older],
                "LastEvaluatedKey": {
                    "atm_id": "ATM-001",
                    "event_key": "older",
                },
            },
            {"Items": [newer]},
        ]

        result = self.repository.list_alarm_events()

        assert result == [newer, older]
        assert len(self.events_table.scan_calls) == 2

    def test_list_alarm_events_handles_empty_table(self) -> None:
        self.events_table.scan_pages = [{"Items": []}]

        result = self.repository.list_alarm_events()

        assert result == []

    def test_get_active_faults_uses_latest_status(self) -> None:
        self.latest_table.item = {
            "atm_id": "ATM-001",
            "detected_faults": [
                FaultCode.HIGH_TEMPERATURE.value,
                FaultCode.LOW_CASH.value,
            ],
        }

        result = self.repository.get_active_faults("ATM-001")

        assert result == (
            FaultCode.HIGH_TEMPERATURE,
            FaultCode.LOW_CASH,
        )

    def test_get_active_faults_returns_empty_when_atm_missing(self) -> None:
        result = self.repository.get_active_faults("ATM-001")

        assert result == ()

    def test_get_active_faults_rejects_invalid_stored_faults(self) -> None:
        self.latest_table.item = {
            "atm_id": "ATM-001",
            "detected_faults": "HIGH_TEMPERATURE",
        }

        with pytest.raises(ValueError, match="must be a list"):
            self.repository.get_active_faults("ATM-001")

    def test_get_active_faults_rejects_unknown_fault_code(self) -> None:
        self.latest_table.item = {
            "atm_id": "ATM-001",
            "detected_faults": ["UNKNOWN_FAULT"],
        }

        with pytest.raises(ValueError, match="unknown fault code"):
            self.repository.get_active_faults("ATM-001")
