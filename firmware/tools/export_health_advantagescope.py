"""Offline Sensor Core v1 JSONL -> AdvantageScope CSV (List).

Only power and equipment-health data are exported. No network, serial,
hardware access, actuator output, or live robot interaction.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import TextIO

SENSORS = ("power", "imu", "tofFront", "presence")
META_FIELDS = (
    "enabled", "online", "hasSample", "health", "ageMs",
    "rateHz", "updateCount", "errorCount", "consecutiveErrors",
)
POWER_FIELDS = ("busVolts", "currentAmps", "watts", "minimumVolts", "peakAbsAmps")


def scalar(value):
    return isinstance(value, (str, bool, int, float)) and (
        not isinstance(value, float) or math.isfinite(value)
    )


def mapping(value):
    return value if isinstance(value, dict) else {}


def convert(source: TextIO, destination: TextIO) -> int:
    """Export one boot segment. Raise on invalid schema or clock regression."""
    writer = csv.writer(destination, lineterminator="\n")
    writer.writerow(("Timestamp", "Key", "Value"))
    origin = last = None
    count = 0
    for line_no, line in enumerate(source, 1):
        if not line.strip():
            continue
        try:
            sample = json.loads(line)
            if not isinstance(sample, dict) or sample.get("schemaVersion") != 1:
                raise ValueError("expected Sensor Core schemaVersion 1")
            uptime = sample.get("uptimeUs")
            if type(uptime) is not int or uptime < 0:
                raise ValueError("missing or invalid uptimeUs")
            if last is not None and uptime <= last:
                raise ValueError("uptime is not increasing; split captures at reset")
            if origin is None:
                origin = uptime
            last = uptime
        except (ValueError, TypeError) as exc:
            raise ValueError(f"line {line_no}: {exc}") from exc

        # Exact microsecond resolution without floating-point timestamp rounding.
        elapsed = uptime - origin
        timestamp = f"{elapsed // 1_000_000}.{elapsed % 1_000_000:06d}"

        def emit(key, value):
            if scalar(value):
                writer.writerow((timestamp, key, json.dumps(value, allow_nan=False)))

        emit("/Health/I2C/started", mapping(sample.get("bus")).get("started"))
        emit("/Health/sensorWorkerMaxUs", sample.get("workerMaxUs"))
        for sensor in SENSORS:
            meta = mapping(mapping(sample.get(sensor)).get("meta"))
            for name in META_FIELDS:
                emit(f"/Health/{sensor}/{name}", meta.get(name))

        power = mapping(sample.get("power"))
        meta = mapping(power.get("meta"))
        derived = mapping(power.get("derived"))
        # Retained old readings are not emitted as new live values.
        age = meta.get("ageMs")
        available = (
            meta.get("online") is True
            and meta.get("hasSample") is True
            and meta.get("health") == "OK"
            and type(age) is int and 0 <= age < 250
            and all(type(derived.get(key)) in (float, int)
                    and scalar(derived[key]) for key in ("busVolts", "currentAmps", "watts"))
        )
        emit("/Power/freshReading", available)
        if available:
            for field in POWER_FIELDS:
                value = derived.get(field)
                if type(value) in (int, float):
                    emit(f"/Power/{field}", value)
        count += 1
    if not count:
        raise ValueError("capture contains no snapshots")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.capture.resolve() == args.output.resolve():
        parser.error("capture and output must be different files")
    # Never overwrite a capture or an existing export.
    try:
        with args.capture.open(encoding="utf-8") as source:
            with args.output.open("x", encoding="utf-8", newline="") as destination:
                try:
                    count = convert(source, destination)
                except Exception:
                    destination.close()
                    args.output.unlink(missing_ok=True)
                    raise
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Export failed: {exc}\n")
    print(f"Exported {count} snapshots to {args.output}")


if __name__ == "__main__":
    main()
