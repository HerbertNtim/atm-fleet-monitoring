
import json
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from atm_fleet_monitoring.mqtt import replay_dataset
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


@pytest.fixture
def valid_telemetry_record():
    return TelemetryMessage(
        message_id="msg-001",
        timestamp=datetime(2026, 12, 1, 0, 0, tzinfo=UTC),
        atm_id="ATM-001",
        status=AtmStatus.ONLINE,
        temperature_c=32.5,
        cash_level_pct=80.0,
        connectivity=Connectivity.CONNECTED,
        hardware_status=HardwareStatus.HEALTHY,
    ).to_dict()


@pytest.fixture
def valid_alarm_record():
    return AlarmEvent(
        event_id="event-001",
        timestamp=datetime(2026, 12, 1, 0, 5, tzinfo=UTC),
        atm_id="ATM-001",
        fault_code=FaultCode.HIGH_TEMPERATURE,
        severity=Severity.WARNING,
        event_status=EventStatus.ACTIVE,
        message="ATM temperature is above the demonstration threshold.",
    ).to_dict()


@pytest.fixture
def dataset_directory(
    tmp_path,
    valid_telemetry_record,
    valid_alarm_record,
):
    (tmp_path / "telemetry.json").write_text(
        json.dumps([valid_telemetry_record]),
        encoding="utf-8",
    )
    (tmp_path / "alarms.json").write_text(
        json.dumps([valid_alarm_record]),
        encoding="utf-8",
    )
    return tmp_path


class TestLoadDataset:
    def test_loads_valid_dataset(self, dataset_directory):
        dataset = replay_dataset.load_dataset(dataset_directory)

        assert isinstance(dataset, DatasetResult)
        assert len(dataset.telemetry) == 1
        assert len(dataset.alarms) == 1
        assert isinstance(dataset.telemetry[0], TelemetryMessage)
        assert isinstance(dataset.alarms[0], AlarmEvent)

    def test_loads_empty_dataset(self, tmp_path):
        (tmp_path / "telemetry.json").write_text("[]", encoding="utf-8")
        (tmp_path / "alarms.json").write_text("[]", encoding="utf-8")

        dataset = replay_dataset.load_dataset(tmp_path)

        assert dataset.telemetry == ()
        assert dataset.alarms == ()

    def test_rejects_non_path_argument(self):
        with pytest.raises(TypeError, match="pathlib.Path"):
            replay_dataset.load_dataset("data")

    def test_rejects_missing_directory(self, tmp_path):
        missing_directory = tmp_path / "missing"

        with pytest.raises(NotADirectoryError):
            replay_dataset.load_dataset(missing_directory)

    @pytest.mark.parametrize(
        "missing_file",
        ["telemetry.json", "alarms.json"],
    )
    def test_rejects_missing_dataset_file(self, tmp_path, missing_file):
        (tmp_path / "telemetry.json").write_text("[]", encoding="utf-8")
        (tmp_path / "alarms.json").write_text("[]", encoding="utf-8")
        (tmp_path / missing_file).unlink()

        with pytest.raises(FileNotFoundError):
            replay_dataset.load_dataset(tmp_path)

    @pytest.mark.parametrize(
        ("filename", "content"),
        [
            ("telemetry.json", "{invalid json"),
            ("alarms.json", "{invalid json"),
        ],
    )
    def test_rejects_invalid_json(self, dataset_directory, filename, content):
        (dataset_directory / filename).write_text(content, encoding="utf-8")

        with pytest.raises(ValueError, match="Invalid JSON"):
            replay_dataset.load_dataset(dataset_directory)

    @pytest.mark.parametrize(
        ("filename", "content"),
        [
            ("telemetry.json", '{"message": "not a list"}'),
            ("alarms.json", '{"message": "not a list"}'),
        ],
    )
    def test_rejects_non_list_json_content(
        self,
        dataset_directory,
        filename,
        content,
    ):
        (dataset_directory / filename).write_text(content, encoding="utf-8")

        with pytest.raises(ValueError):
            replay_dataset.load_dataset(dataset_directory)

    @pytest.mark.parametrize(
        ("filename", "records"),
        [
            ("telemetry.json", ["not a dictionary"]),
            ("alarms.json", ["not a dictionary"]),
        ],
    )
    def test_rejects_non_dictionary_records(
        self,
        dataset_directory,
        filename,
        records,
    ):
        (dataset_directory / filename).write_text(
            json.dumps(records),
            encoding="utf-8",
        )

        with pytest.raises(ValueError, match="index 0"):
            replay_dataset.load_dataset(dataset_directory)

    @pytest.mark.parametrize(
        ("filename", "records"),
        [
            ("telemetry.json", [{"invalid": "telemetry"}]),
            ("alarms.json", [{"invalid": "alarm"}]),
        ],
    )
    def test_rejects_invalid_schema_records(
        self,
        dataset_directory,
        filename,
        records,
    ):
        (dataset_directory / filename).write_text(
            json.dumps(records),
            encoding="utf-8",
        )

        with pytest.raises(ValueError, match="index 0"):
            replay_dataset.load_dataset(dataset_directory)


class TestBuildArgumentParser:
    def test_default_arguments(self, monkeypatch):
        monkeypatch.setattr("sys.argv", ["replay-dataset"])

        args = replay_dataset.build_argument_parser().parse_args()

        assert args.speed == 300.0
        assert isinstance(args.data_dir, Path)

    def test_accepts_custom_arguments(self, monkeypatch, tmp_path):
        monkeypatch.setattr(
            "sys.argv",
            [
                "replay-dataset",
                "--speed",
                "60",
                "--data-dir",
                str(tmp_path),
            ],
        )

        args = replay_dataset.build_argument_parser().parse_args()

        assert args.speed == 60.0
        assert args.data_dir == tmp_path


class TestMain:
    def test_invalid_speed_is_rejected(self, monkeypatch):
        monkeypatch.setattr(
            "sys.argv",
            ["replay-dataset", "--speed", "0"],
        )

        with pytest.raises(SystemExit) as exc_info:
            replay_dataset.main()

        assert exc_info.value.code == 2

    def test_empty_dataset_exits_without_loading_aws_config(
        self,
        monkeypatch,
        tmp_path,
    ):
        (tmp_path / "telemetry.json").write_text("[]", encoding="utf-8")
        (tmp_path / "alarms.json").write_text("[]", encoding="utf-8")

        monkeypatch.setattr(
            "sys.argv",
            ["replay-dataset", "--data-dir", str(tmp_path)],
        )

        config_mock = MagicMock()
        monkeypatch.setattr(
            replay_dataset.MqttConfig,
            "from_env",
            config_mock,
        )

        result = replay_dataset.main()

        assert result == 0
        config_mock.assert_not_called()

    def test_dataset_loading_failure_returns_nonzero(
        self,
        monkeypatch,
        tmp_path,
    ):
        monkeypatch.setattr(
            "sys.argv",
            ["replay-dataset", "--data-dir", str(tmp_path / "missing")],
        )

        result = replay_dataset.main()

        assert result == 1

    def test_aws_configuration_failure_returns_nonzero(
        self,
        monkeypatch,
        dataset_directory,
    ):
        monkeypatch.setattr(
            "sys.argv",
            [
                "replay-dataset",
                "--data-dir",
                str(dataset_directory),
            ],
        )
        monkeypatch.setattr(
            replay_dataset.MqttConfig,
            "from_env",
            MagicMock(side_effect=ValueError("Missing AWS IoT settings")),
        )

        result = replay_dataset.main()

        assert result == 1

    def test_successful_replay_returns_zero(
        self,
        monkeypatch,
        dataset_directory,
    ):
        monkeypatch.setattr(
            "sys.argv",
            [
                "replay-dataset",
                "--data-dir",
                str(dataset_directory),
            ],
        )

        config = MagicMock()
        publisher = MagicMock()
        summary = SimpleNamespace(successful=True)

        monkeypatch.setattr(
            replay_dataset.MqttConfig,
            "from_env",
            MagicMock(return_value=config),
        )

        publisher_context = MagicMock()
        publisher_context.__enter__.return_value = publisher
        publisher_context.__exit__.return_value = False

        publisher_class = MagicMock(return_value=publisher_context)
        monkeypatch.setattr(
            replay_dataset,
            "MqttPublisher",
            publisher_class,
        )

        replayer = MagicMock()
        replayer.replay.return_value = summary

        replayer_class = MagicMock(return_value=replayer)
        monkeypatch.setattr(
            replay_dataset,
            "DatasetReplayer",
            replayer_class,
        )

        print_summary = MagicMock()
        monkeypatch.setattr(
            replay_dataset,
            "print_summary",
            print_summary,
        )

        result = replay_dataset.main()

        assert result == 0
        publisher_class.assert_called_once_with(config)
        replayer_class.assert_called_once_with(
            publisher = publisher,
            speed=300.0,
        )
        replayer.replay.assert_called_once()
        print_summary.assert_called_once_with(summary)

    def test_unsuccessful_replay_returns_nonzero(
        self,
        monkeypatch,
        dataset_directory,
    ):
        monkeypatch.setattr(
            "sys.argv",
            [
                "replay-dataset",
                "--data-dir",
                str(dataset_directory),
            ],
        )
        monkeypatch.setattr(
            replay_dataset.MqttConfig,
            "from_env",
            MagicMock(return_value=MagicMock()),
        )

        publisher_context = MagicMock()
        publisher_context.__enter__.return_value = MagicMock()
        publisher_context.__exit__.return_value = False

        monkeypatch.setattr(
            replay_dataset,
            "MqttPublisher",
            MagicMock(return_value=publisher_context),
        )

        summary = SimpleNamespace(successful=False)
        replayer = MagicMock()
        replayer.replay.return_value = summary

        monkeypatch.setattr(
            replay_dataset,
            "DatasetReplayer",
            MagicMock(return_value=replayer),
        )
        monkeypatch.setattr(
            replay_dataset,
            "print_summary",
            MagicMock(),
        )

        result = replay_dataset.main()

        assert result == 1

    def test_replay_execution_exception_returns_nonzero(
        self,
        monkeypatch,
        dataset_directory,
    ):
        monkeypatch.setattr(
            "sys.argv",
            [
                "replay-dataset",
                "--data-dir",
                str(dataset_directory),
            ],
        )
        monkeypatch.setattr(
            replay_dataset.MqttConfig,
            "from_env",
            MagicMock(return_value=MagicMock()),
        )

        publisher_context = MagicMock()
        publisher_context.__enter__.return_value = MagicMock()
        publisher_context.__exit__.return_value = False

        monkeypatch.setattr(
            replay_dataset,
            "MqttPublisher",
            MagicMock(return_value=publisher_context),
        )

        replayer = MagicMock()
        replayer.replay.side_effect = RuntimeError("Connection failed")

        monkeypatch.setattr(
            replay_dataset,
            "DatasetReplayer",
            MagicMock(return_value=replayer),
        )

        result = replay_dataset.main()

        assert result == 1
