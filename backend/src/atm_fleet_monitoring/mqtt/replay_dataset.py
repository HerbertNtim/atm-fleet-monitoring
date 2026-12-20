
import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from atm_fleet_monitoring.mqtt.config import MqttConfig
from atm_fleet_monitoring.mqtt.publisher import MqttPublisher
from atm_fleet_monitoring.mqtt.replay import DatasetReplayer, ReplaySummary
from atm_fleet_monitoring.schemas import AlarmEvent, TelemetryMessage
from atm_fleet_monitoring.simulator.dataset import DatasetResult


def load_dataset(data_dir: Path) -> DatasetResult:
    """Load and validate exported telemetry and alarm JSON files."""

    telemetry_path = data_dir / "telemetry.json"
    alarms_path = data_dir / "alarms.json"

    for path in (telemetry_path, alarms_path):
        if not path.is_file():
            raise FileNotFoundError(f"Dataset file not found: {path}")

    with telemetry_path.open("r", encoding="utf-8") as file:
        telemetry_data: Any = json.load(file)

    with alarms_path.open("r", encoding="utf-8") as file:
        alarms_data: Any = json.load(file)

    if not isinstance(telemetry_data, list):
        raise ValueError("telemetry.json must contain a JSON array.")

    if not isinstance(alarms_data, list):
        raise ValueError("alarms.json must contain a JSON array.")

    telemetry_records = []

    for index, record in enumerate(telemetry_data):
        if not isinstance(record, dict):
            raise ValueError(
                f"Invalid telemetry record at index {index}: "
                "expected a JSON object."
            )

        telemetry_records.append(TelemetryMessage.from_dict(record))

    alarm_records = []

    for index, record in enumerate(alarms_data):
        if not isinstance(record, dict):
            raise ValueError(
                f"Invalid alarm record at index {index}: "
                "expected a JSON object."
            )

        alarm_records.append(AlarmEvent.from_dict(record))

    return DatasetResult(
        telemetry=tuple(telemetry_records),
        alarms=tuple(alarm_records),
    )


def build_argument_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""

    project_root = Path(__file__).resolve().parents[4]
    default_data_dir = project_root / "data"

    parser = argparse.ArgumentParser(
        description="Replay historical ATM fleet data to AWS IoT Core."
    )

    parser.add_argument(
        "--speed",
        type=float,
        default=300.0,
        help="Replay speed multiplier (default: 300).",
    )

    parser.add_argument(
        "--data-dir",
        type=Path,
        default=default_data_dir,
        help="Directory containing telemetry.json and alarms.json.",
    )

    return parser


def print_summary(summary: ReplaySummary) -> None:
    """Display the results of a dataset replay."""

    print("\nReplay Summary")
    print("=" * 40)
    print(f"Total messages:     {summary.total_messages:,}")
    print(f"Published messages: {summary.published_messages:,}")
    print(f"Failed messages:    {summary.failed_messages:,}")
    print(f"Successful:         {summary.successful}")

    if summary.failures:
        print("\nPublishing failures")
        print("-" * 40)

        for failure in summary.failures[:20]:
            print(
                f"{failure.timestamp.isoformat()} | "
                f"{failure.atm_id} | "
                f"{failure.message_type} | "
                f"{failure.error}"
            )

        if len(summary.failures) > 20:
            print(
                f"... and {len(summary.failures) - 20:,} "
                "additional failures."
            )


def main() -> int:
    """Load and replay the historical ATM dataset."""

    parser = build_argument_parser()
    args = parser.parse_args()

    if not math.isfinite(args.speed) or args.speed <= 0:
        parser.error("--speed must be a finite number greater than zero.")

    try:
        dataset = load_dataset(args.data_dir)

        total_messages = len(dataset.telemetry) + len(dataset.alarms)

        print("ATM Fleet MQTT Dataset Replay")
        print("=" * 40)
        print(f"Data directory: {args.data_dir}")
        print(f"Telemetry records: {len(dataset.telemetry):,}")
        print(f"Alarm events: {len(dataset.alarms):,}")
        print(f"Total messages: {total_messages:,}")
        print(f"Replay speed: {args.speed:g}x")

        if total_messages == 0:
            print("\nDataset is empty. Nothing to replay.")
            return 0

        config = MqttConfig.from_env()

    except json.JSONDecodeError as exc:
        print(
            f"\nInvalid JSON in dataset: {exc}",
            file=sys.stderr,
        )
        return 1

    except (ValueError, FileNotFoundError, OSError) as exc:
        print(f"\nReplay setup failed: {exc}", file=sys.stderr)
        return 1

    try:
        with MqttPublisher(config) as publisher:
            replayer = DatasetReplayer(
                publisher=publisher,
                speed=args.speed,
            )

            summary = replayer.replay(dataset)

        print_summary(summary)

        return 0 if summary.successful else 1

    except Exception as exc:
        print(f"\nReplay failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
