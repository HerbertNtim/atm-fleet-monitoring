
import csv
import json
from pathlib import Path
from typing import Literal

from atm_fleet_monitoring.simulator.dataset import DatasetResult

ExportFormat = Literal["csv", "json"]


def _write_json(records: list[dict], file_path: Path) -> None:
    """Write records to a JSON file."""

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=2, ensure_ascii=False)


def _write_csv(records: list[dict], file_path: Path) -> None:
    """Write records to a CSV file."""

    if not records:
        file_path.write_text("", encoding="utf-8")
        return

    fieldnames = list(records[0].keys())

    with file_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for record in records:
            csv_record = {
                key: (
                    json.dumps(value, ensure_ascii=False)
                    if isinstance(value, (list, dict))
                    else value
                )
                for key, value in record.items()
            }
            writer.writerow(csv_record)


def export_dataset(
    dataset: DatasetResult,
    output_dir: str | Path,
    formats: tuple[ExportFormat, ...] = ("csv", "json"),
) -> dict[str, Path]:
    """Export telemetry and alarm records in the selected formats."""

    if not formats:
        raise ValueError("At least one export format must be selected.")

    if len(set(formats)) != len(formats):
        raise ValueError("Duplicate export formats are not allowed.")

    supported_formats = {"csv", "json"}

    if not set(formats).issubset(supported_formats):
        raise ValueError("Only CSV and JSON export formats are supported.")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    telemetry_records = [
        record.to_dict() for record in dataset.telemetry
    ]

    alarm_records = [
        record.to_dict() for record in dataset.alarms
    ]

    exported_files: dict[str, Path] = {}

    for export_format in formats:
        telemetry_path = output_path / f"telemetry.{export_format}"
        alarms_path = output_path / f"alarms.{export_format}"

        if export_format == "json":
            _write_json(telemetry_records, telemetry_path)
            _write_json(alarm_records, alarms_path)

        elif export_format == "csv":
            _write_csv(telemetry_records, telemetry_path)
            _write_csv(alarm_records, alarms_path)

        exported_files[f"telemetry_{export_format}"] = telemetry_path
        exported_files[f"alarms_{export_format}"] = alarms_path

    return exported_files
