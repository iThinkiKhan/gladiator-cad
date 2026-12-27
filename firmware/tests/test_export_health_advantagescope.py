"""Synthetic fixtures; no robot or network access."""
import csv
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from export_health_advantagescope import convert


def snapshot(uptime, healthy=True):
    return {
        "schemaVersion": 1, "uptimeUs": uptime,
        "bus": {"started": True}, "workerMaxUs": 350,
        "power": {
            "meta": {"online": healthy, "hasSample": True,
                     "health": "OK" if healthy else "OFFLINE",
                     "ageMs": 5 if healthy else 900, "updateCount": 10},
            "derived": {"busVolts": 15.8, "currentAmps": 0.25, "watts": 3.95,
                        "minimumVolts": None, "peakAbsAmps": 0.3},
        },
        "imu": {"meta": {"health": "OK", "rateHz": 50},
                "derived": {"yawDeg": 45}},
        "tofFront": {"meta": {"health": "ERROR", "errorCount": 4}},
        "presence": {"meta": {"health": "OFFLINE", "ageMs": None}},
        "controller": {"leftPercent": 42},
    }


def source(*snapshots):
    return io.StringIO("".join(json.dumps(s) + "\n" for s in snapshots))


class ExportTests(unittest.TestCase):
    def test_supported_fields_and_exact_relative_clock(self):
        output = io.StringIO()
        self.assertEqual(convert(source(snapshot(10_000_000), snapshot(11_234_567, False)), output), 2)
        rows = list(csv.DictReader(io.StringIO(output.getvalue())))
        self.assertEqual(set(rows[0]), {"Timestamp", "Key", "Value"})
        values = {(r["Timestamp"], r["Key"]): r["Value"] for r in rows}
        self.assertEqual(values["0.000000", "/Power/busVolts"], "15.8")
        self.assertEqual(values["1.234567", "/Power/freshReading"], "false")
        self.assertNotIn(("1.234567", "/Power/busVolts"), values)
        self.assertNotIn(("0.000000", "/Power/minimumVolts"), values)
        self.assertEqual(values["1.234567", "/Health/power/health"], '"OFFLINE"')
        self.assertFalse(any("yaw" in k or "controller" in k for _, k in values))

    def test_regression_rejected(self):
        with self.assertRaisesRegex(ValueError, "split captures at reset"):
            convert(source(snapshot(100), snapshot(50)), io.StringIO())

    def test_invalid_schema_rejected(self):
        with self.assertRaisesRegex(ValueError, "schemaVersion"):
            convert(source({"uptimeUs": 100}), io.StringIO())

    def test_empty_capture_rejected(self):
        with self.assertRaisesRegex(ValueError, "no snapshots"):
            convert(io.StringIO(""), io.StringIO())

    def test_null_and_nonfinite_power_not_fresh(self):
        item = snapshot(10)
        item["power"]["derived"]["busVolts"] = float("nan")
        output = io.StringIO()
        convert(source(item), output)
        rows = list(csv.DictReader(io.StringIO(output.getvalue())))
        self.assertTrue(any(r["Key"] == "/Power/freshReading" and r["Value"] == "false" for r in rows))
        self.assertFalse(any(r["Key"] == "/Power/busVolts" for r in rows))


    def test_invalid_age_and_numeric_boolean(self):
        item = snapshot(10)
        item["power"]["meta"]["ageMs"] = -1
        item["power"]["derived"]["watts"] = True
        output = io.StringIO()
        convert(source(item), output)
        rows = list(csv.DictReader(io.StringIO(output.getvalue())))
        self.assertTrue(any(r["Key"] == "/Power/freshReading" and r["Value"] == "false" for r in rows))


if __name__ == "__main__":
    unittest.main()
