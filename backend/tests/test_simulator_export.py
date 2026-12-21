
import csv
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from atm_fleet_monitoring.schemas import (
    AlarmEvent,
    AtmStatus,
    Connectivity,
    EventStatus,
    FaultCode,
    HardwareStatus,
    Severity,
    TelemetryMessage,
)
from atm_fleet_monitoring.simulator.dataset import DatasetResult
from atm_fleet_monitoring.simulator.export import export_dataset


TIMESTAMP = datetime(2026, 12, 1, 0, 0, tzinfo=UTC)


def make_telemetry() -> TelemetryMessage:
    return TelemetryMessage(
        message_id="MSG-001",
        timestamp=TIMESTAMP,
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=32.5,
        cash_level_pct=85.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
        simulated_faults=(),
    )


def make_alarm() -> AlarmEvent:
    return AlarmEvent(
        event_id="EVT-001",
        timestamp=TIMESTAMP,
        atm_id="ATM-001",
        fault_code=FaultCode.HIGH_TEMPERATURE,
        severity=Severity.WARNING,
        event_status=EventStatus.ACTIVE,
        message="ATM temperature exceeded the threshold.",
    )


def make_dataset() -> DatasetResult:
    return DatasetResult(
        telemetry=(make_telemetry(),),
        alarms=(make_alarm(),),
    )


class TestExportDataset:
    def test_exports_csv_and_json_by_default(
        self,
        tmp_path: Path,
    ) -> None:
        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=tmp_path,
        )

        expected_keys = {
            "telemetry_csv",
            "alarms_csv",
            "telemetry_json",
            "alarms_json",
        }

        assert set(exported) == expected_keys

        for path in exported.values():
            assert path.is_file()

    def test_returns_correct_file_paths(
        self,
        tmp_path: Path,
    ) -> None:
        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=tmp_path,
        )

        assert exported["telemetry_csv"] == tmp_path / "telemetry.csv"
        assert exported["alarms_csv"] == tmp_path / "alarms.csv"
        assert exported["telemetry_json"] == tmp_path / "telemetry.json"
        assert exported["alarms_json"] == tmp_path / "alarms.json"

    def test_creates_output_directory_if_missing(
        self,
        tmp_path: Path,
    ) -> None:
        output_dir = tmp_path / "nested" / "dataset"

        export_dataset(
            dataset=make_dataset(),
            output_dir=output_dir,
        )

        assert output_dir.is_dir()

    def test_accepts_string_output_directory(
        self,
        tmp_path: Path,
    ) -> None:
        output_dir = str(tmp_path / "dataset")

        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=output_dir,
            formats=("json",),
        )

        assert exported["telemetry_json"].is_file()
        assert exported["alarms_json"].is_file()

    def test_exports_json_only(
        self,
        tmp_path: Path,
    ) -> None:
        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=tmp_path,
            formats=("json",),
        )

        assert set(exported) == {
            "telemetry_json",
            "alarms_json",
        }

    def test_exports_csv_only(
        self,
        tmp_path: Path,
    ) -> None:
        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=tmp_path,
            formats=("csv",),
        )

        assert set(exported) == {
            "telemetry_csv",
            "alarms_csv",
        }

    def test_exports_valid_telemetry_json(
        self,
        tmp_path: Path,
    ) -> None:
        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=tmp_path,
            formats=("json",),
        )

        with exported["telemetry_json"].open(
            "r",
            encoding="utf-8",
        ) as file:
            records = json.load(file)

        assert len(records) == 1
        assert records[0]["message_id"] == "MSG-001"
        assert records[0]["atm_id"] == "ATM-001"
        assert records[0]["temperature_c"] == 32.5
        assert records[0]["status"] == "ONLINE"

    def test_exports_valid_alarm_json(
        self,
        tmp_path: Path,
    ) -> None:
        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=tmp_path,
            formats=("json",),
        )

        with exported["alarms_json"].open(
            "r",
            encoding="utf-8",
        ) as file:
            records = json.load(file)

        assert len(records) == 1
        assert records[0]["event_id"] == "EVT-001"
        assert records[0]["atm_id"] == "ATM-001"
        assert records[0]["fault_code"] == "HIGH_TEMPERATURE"
        assert records[0]["severity"] == "WARNING"
        assert records[0]["event_status"] == "ACTIVE"

    def test_exports_valid_telemetry_csv(
        self,
        tmp_path: Path,
    ) -> None:
        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=tmp_path,
            formats=("csv",),
        )

        with exported["telemetry_csv"].open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            records = list(csv.DictReader(file))

        assert len(records) == 1
        assert records[0]["message_id"] == "MSG-001"
        assert records[0]["atm_id"] == "ATM-001"
        assert records[0]["temperature_c"] == "32.5"
        assert records[0]["status"] == "ONLINE"

    def test_exports_valid_alarm_csv(
        self,
        tmp_path: Path,
    ) -> None:
        exported = export_dataset(
            dataset=make_dataset(),
            output_dir=tmp_path,
            formats=("csv",),
        )

        with exported["alarms_csv"].open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            records = list(csv.DictReader(file))

        assert len(records) == 1
        assert records[0]["event_id"] == "EVT-001"
        assert records[0]["atm_id"] == "ATM-001"
        assert records[0]["fault_code"] == "HIGH_TEMPERATURE"
        assert records[0]["severity"] == "WARNING"

    def test_exports_empty_dataset(
        self,
        tmp_path: Path,
    ) -> None:
        dataset = DatasetResult(
            telemetry=(),
            alarms=(),
        )

        exported = export_dataset(
            dataset=dataset,
            output_dir=tmp_path,
        )

        for path in exported.values():
            assert path.is_file()

    def test_empty_json_exports_contain_empty_arrays(
        self,
        tmp_path: Path,
    ) -> None:
        dataset = DatasetResult(
            telemetry=(),
            alarms=(),
        )

        exported = export_dataset(
            dataset=dataset,
            output_dir=tmp_path,
            formats=("json",),
        )

        for path in exported.values():
            with path.open("r", encoding="utf-8") as file:
                assert json.load(file) == []

    def test_empty_csv_exports_are_empty_files(
        self,
        tmp_path: Path,
    ) -> None:
        dataset = DatasetResult(
            telemetry=(),
            alarms=(),
        )

        exported = export_dataset(
            dataset=dataset,
            output_dir=tmp_path,
            formats=("csv",),
        )

        for path in exported.values():
            assert path.read_text(encoding="utf-8") == ""

    def test_rejects_empty_format_selection(
        self,
        tmp_path: Path,
    ) -> None:
        with pytest.raises(
            ValueError,
            match="At least one export format",
        ):
            export_dataset(
                dataset=make_dataset(),
                output_dir=tmp_path,
                formats=(),
            )

    def test_rejects_duplicate_formats(
        self,
        tmp_path: Path,
    ) -> None:
        with pytest.raises(
            ValueError,
            match="Duplicate export formats",
        ):
            export_dataset(
                dataset=make_dataset(),
                output_dir=tmp_path,
                formats=("json", "json"),
            )

    def test_rejects_unsupported_format(
        self,
        tmp_path: Path,
    ) -> None:
        with pytest.raises(
            ValueError,
            match="Only CSV and JSON",
        ):
            export_dataset(
                dataset=make_dataset(),
                output_dir=tmp_path,
                formats=("xml",),  # type: ignore[arg-type]
            )
