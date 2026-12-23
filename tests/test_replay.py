"""Offline checks for the forecast-backtesting skill."""

import csv
import json
import sys
import unittest
from datetime import timedelta
from pathlib import Path
from statistics import mean

SKILL = Path(__file__).resolve().parents[1] / "skills" / "forecast-backtesting"
sys.path.insert(0, str(SKILL / "scripts"))
from replay import snapshot, speed, utc

DEADLINE = "2026-12-10T20:00:00Z"
TARGETS = [f"2026-12-11T{h:02}:00:00Z" for h in range(0, 24, 3)]


class ReplayTests(unittest.TestCase):
    def setUp(self):
        with (SKILL / "assets/montevideo-wind.csv").open(newline="") as f:
            self.rows = list(csv.DictReader(f))

    def test_one_minute_changes_the_run(self):
        a, fast = snapshot(reversed(self.rows), DEADLINE, TARGETS, delay_minutes=120)
        b, slow = snapshot(self.rows, "2026-12-10T17:00:00-03:00", TARGETS, delay_minutes=121)
        self.assertEqual((a, b), (utc("2026-12-10T18:00Z"), utc("2026-12-10T12:00Z")))
        self.assertEqual([r["forecasted_time"] for r in fast], TARGETS)
        changes = [abs(speed(x) - speed(y)) for x, y in zip(fast, slow, strict=True)]
        self.assertAlmostEqual(mean(changes), 0.47, places=2)
        self.assertAlmostEqual(max(changes), 0.81, places=2)
        self.assertEqual(TARGETS[changes.index(max(changes))], "2026-12-11T18:00:00Z")

    def test_exact_run_cannot_fall_back(self):
        for run in ("2026-12-10T15:00Z", "2026-12-10T18:00Z"):
            with self.subTest(run=run), self.assertRaisesRegex(ValueError, "No matching"):
                snapshot(self.rows, DEADLINE, TARGETS, delay_minutes=150, exact_run=run)

    def test_one_late_input_cannot_be_filled_from_another_run(self):
        for row in self.rows:
            row["available_at"] = DEADLINE
        snapshot(self.rows, DEADLINE, TARGETS)
        self.rows[-1]["available_at"] = "2026-12-10T20:00:01Z"
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            snapshot(self.rows, DEADLINE, TARGETS)

    def test_invalid_series(self):
        for rows, reason in [
            (self.rows[:-1], "Incomplete"),
            (self.rows + [self.rows[-1]], "Duplicate"),
            (self.rows[:-1] + [dict(self.rows[-1], lat="0")], "Mixed"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                snapshot(rows, DEADLINE, TARGETS, delay_minutes=90)
        with self.assertRaisesRegex(ValueError, "available_at"):
            snapshot(self.rows, DEADLINE, TARGETS)
        with self.assertRaisesRegex(ValueError, "UTC offset"):
            snapshot(self.rows, DEADLINE[:-1], TARGETS, delay_minutes=90)

    def test_request_time_axes(self):
        def request(name):
            return json.loads((SKILL / "assets" / name).read_text())

        denver = request("denver-run.json")
        self.assertEqual(denver["endpoint"], "runs")
        run, = denver["request"]["timesList"]
        for field in ("minLeadTime", "maxLeadTime"):
            self.assertEqual(denver["request"][field], "30h")
        self.assertEqual(utc(run) + timedelta(hours=30), utc("2022-12-22T00:00Z"))

        houston = request("houston-day.json")
        self.assertEqual(houston["endpoint"], "timeseries")
        body = houston["request"]
        start = utc(body["fromTime"])
        self.assertEqual(start, utc("2026-04-04T00:00Z"))
        self.assertEqual(utc(body["untilTime"]) - start, timedelta(hours=24))
        self.assertEqual(utc(body["asOf"]), utc("2026-04-03T18:00Z"))
