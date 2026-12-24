"""Contract tests for the standalone day checker, using synthetic plans."""

import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/strannik/scripts/check_day.py"
RU_SCRIPT = ROOT / "locales/ru/skills/strannik/scripts/check_day.py"
check = runpy.run_path(str(SCRIPT))["check"]


def stop(key="hall", **overrides):
    """Make a visit with an early arrival and a break outside the venue."""
    return {
        "id": key, "walk": 5, "open": "09:20", "queue": 3, "control": 2,
        "admit_by": "09:40", "visit": 20, "out_by": "10:00", "rest": 10,
        **overrides,
    }


def plan(*stops, **overrides):
    """Return a fresh single-day plan for each test."""
    return {
        "date": "2024-02-29", "zone": "UTC", "start": "09:00",
        "stops": list(stops) or [stop()], **overrides,
    }


class ScheduleTests(unittest.TestCase):
    def test_wait_for_opening_and_fixed_session(self):
        session = stop(
            "show", walk=10, open="10:00", admit_by="10:15", fixed="10:30",
            out_by="10:50", rest=0,
        )
        result = check(plan(stop(), session))
        self.assertEqual(result["status"], "FITS")
        self.assertEqual(result["end"], "10:50")
        self.assertEqual(result["rows"], [
            {
                "id": "hall", "arrival": "09:05", "ready": "09:25", "start": "09:25",
                "finish": "09:45", "leave": "09:55", "slack_min": {"entry": 15, "exit": 15},
            },
            {
                "id": "show", "arrival": "10:05", "ready": "10:10", "start": "10:30",
                "finish": "10:50", "leave": "10:50", "slack_min": {"entry": 5, "exit": 0},
            },
        ])

    def test_zero_is_known_and_both_limits_are_inclusive(self):
        instant = stop(
            walk=0, open="00:00", queue=0, control=0, admit_by="00:00",
            fixed="00:00", visit=0, out_by="00:00", rest=0,
        )
        result = check(plan(instant, start="00:00"))
        self.assertEqual(result["status"], "FITS")
        self.assertEqual(result["end"], "00:00")
        self.assertEqual(result["rows"][0]["slack_min"], {"entry": 0, "exit": 0})

    def test_rest_is_after_the_exit_deadline(self):
        result = check(plan(stop(out_by="09:45", fixed=None)))
        self.assertEqual(result["status"], "FITS")
        self.assertEqual(result["rows"][0]["slack_min"]["exit"], 0)
        self.assertEqual(result["end"], "09:55")

    def test_missed_entry_never_invents_a_session_or_continues(self):
        for admit_by, fixed in (("09:40", "09:24"), ("09:24", "09:35"), ("09:24", None)):
            with self.subTest(admit_by=admit_by, fixed=fixed):
                result = check(plan(stop(admit_by=admit_by, fixed=fixed), stop("later")))
                self.assertEqual(result["status"], "MISSED")
                self.assertEqual(result["at"], "hall")
                self.assertNotIn("end", result)
                self.assertEqual(result["rows"], [{
                    "id": "hall", "arrival": "09:05", "ready": "09:25",
                    "slack_min": {"entry": -1}, "missed": ["entry"],
                }])

    def test_fixed_session_exceeds_exit_limit(self):
        result = check(plan(stop(fixed="09:41"), stop("later")))
        self.assertEqual(result["status"], "MISSED")
        row, = result["rows"]
        self.assertEqual(row["finish"], "10:01")
        self.assertEqual(row["slack_min"], {"entry": 15, "exit": -1})
        self.assertEqual(row["missed"], ["exit"])

    def test_missing_and_null_fields_stop_at_first_unknown(self):
        partial = stop("partial", queue=None, control=0)
        del partial["visit"]
        result = check(plan(stop(), partial, stop("later")))
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["at"], "partial")
        first, second = result["rows"]
        self.assertEqual(first["leave"], "09:55")
        self.assertEqual(second, {"id": "partial", "unknown": ["queue", "visit"]})
        self.assertNotIn("end", result)

    def test_midnight_is_reported_at_every_stage(self):
        for field, event, missed in (
            ("walk", "ready", ["entry", "day_boundary"]),
            ("control", "ready", ["entry", "day_boundary"]),
            ("visit", "finish", ["exit", "day_boundary"]),
            ("rest", "leave", ["day_boundary"]),
        ):
            with self.subTest(field=field):
                last = stop(
                    walk=0, open="23:59", queue=0, control=0, admit_by="23:59",
                    visit=0, out_by="23:59", rest=0,
                )
                last[field] = 1
                result = check(plan(last, start="23:59"))
                self.assertEqual(result["status"], "MISSED")
                row, = result["rows"]
                self.assertEqual(row[event], "24:00")
                self.assertEqual(row["missed"], missed)


class ValidationTests(unittest.TestCase):
    def test_structure_and_calendar(self):
        for data, field in (
            ([], "plan"), ({}, "date"), (plan(date=True), "date"),
            (plan(date="2023-02-29"), "date"), (plan(date="20240229"), "date"),
            (plan(zone=[]), "zone"), (plan(zone="Invalid/Zone"), "zone"),
            (plan(start=None), "start"), (plan(start="24:00"), "start"),
            (plan(stops={}), "stops"), (plan(stops=[]), "stops"),
            (plan(None), "stops"), (plan({}), "id"), (plan(stop("  ")), "id"),
            (plan(stop(1)), "id"), (plan(stop(), stop()), "id"),
            (plan(stop(zone="Europe/Paris")), "zone"), (plan(stop(date="2024-03-01")), "date"),
        ):
            with self.subTest(data=data):
                with self.assertRaisesRegex(ValueError, field):
                    check(data)

    def test_invalid_values_have_a_field_path_even_beside_unknowns(self):
        for field, values in (
            ("walk", (-1, 0.5, "0", True, False, [], {})),
            ("open", ("9:00", "09:60", "09:00:00", 900, False)),
            ("fixed", ("25:00", "", 0, [])),
        ):
            for value in values:
                with self.subTest(field=field, value=value):
                    with self.assertRaisesRegex(ValueError, rf"stops\[0\]\.{field}"):
                        check(plan(stop(visit=None, **{field: value})))

    def test_invalid_windows_are_rejected_before_computation(self):
        for fields in (
            {"admit_by": "09:19"}, {"out_by": "09:39"},
            {"fixed": "09:19"}, {"fixed": "10:01"},
        ):
            with self.subTest(fields=fields):
                with self.assertRaisesRegex(ValueError, r"stops\[1\]"):
                    check(plan(stop(queue=None), stop("bad", **fields)))

    def test_offset_changes_and_skipped_date(self):
        for zone, day in (
            ("Europe/Paris", "2024-03-31"), ("Europe/Paris", "2024-10-27"),
            ("Pacific/Apia", "2011-12-30"),
        ):
            with self.subTest(zone=zone, day=day):
                with self.assertRaisesRegex(ValueError, "offset"):
                    check(plan(zone=zone, date=day))
        previous = check(plan(zone="Pacific/Apia", date="2011-12-29"))
        self.assertEqual(previous["status"], "FITS")


class BoundsTests(unittest.TestCase):
    def limits(self, data):
        result = check(data, bounds=True)
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertNotIn("end", result)
        row = result["rows"][-1]
        self.assertFalse({"start", "finish", "leave", "ready", "arrival"} & row.keys())
        return row["bounds"]

    def test_inclusive_window_against_every_minute_of_the_day(self):
        show = stop(walk=7, open="14:10", queue=4, control=3, admit_by="14:35",
                    fixed="unknown", visit=18, out_by="14:45", rest=0)
        data = plan(show, stop("later"), start="14:00")
        self.assertEqual(len(check(data, bounds=True)["rows"]), 1)
        self.assertNotIn("bounds", check(data)["rows"][0])
        bounds = self.limits(data)
        self.assertEqual(bounds, {"state": "CONDITIONAL", "fixed_window": ["14:17", "14:27"]})
        for minute in range(1440):
            time = f"{minute // 60:02}:{minute % 60:02}"
            lo, hi = bounds["fixed_window"]
            # Times outside the venue's opening interval are invalid inputs.
            if not "14:10" <= time <= "14:45":
                self.assertFalse(lo <= time <= hi)
                with self.assertRaisesRegex(ValueError, "fixed"):
                    check(plan(dict(show, fixed=time), start="14:00"))
                continue
            actual = check(plan(dict(show, fixed=time), start="14:00"))
            self.assertEqual(actual["status"] == "FITS", lo <= time <= hi, time)

    def test_known_miss_and_exact_zero_are_different(self):
        show = stop(walk=25, queue=None, fixed="09:24")
        self.assertEqual(self.limits(plan(show)),
                         {"state": "IMPOSSIBLE", "constraint": "entry", "short_by_min": 3})
        self.assertEqual(self.limits(plan(dict(show, walk=22))),
                         {"state": "CONDITIONAL", "individual_max_min": {"queue": 0}})

    def test_session_can_start_after_admission_after_previous_stop(self):
        show = stop("next", walk=5, open="10:00", queue=0, control=0,
                    fixed="unknown", admit_by="10:00", out_by="10:30")
        self.assertEqual(self.limits(plan(stop(), show))["fixed_window"], ["10:00", "10:10"])
        self.assertEqual(self.limits(plan(stop(), dict(show, walk=6)))["constraint"], "entry")

    def test_known_session_cannot_slide_and_rest_must_end_today(self):
        show = stop(fixed="09:41", queue=None)
        self.assertEqual(self.limits(plan(show)),
                         {"state": "IMPOSSIBLE", "constraint": "exit", "short_by_min": 1})
        late = stop(open="23:30", admit_by="23:40", out_by="23:59", fixed="unknown",
                    walk=0, queue=0, control=0, rest=9)
        self.assertEqual(self.limits(plan(late))["fixed_window"], ["23:30", "23:30"])
        self.assertEqual(self.limits(plan(dict(late, rest=10))),
                         {"state": "IMPOSSIBLE", "constraint": "day_boundary", "short_by_min": 1})

    def test_individual_limits_are_not_a_joint_budget(self):
        partial = stop(queue=None, control=None, fixed="unknown")
        self.assertEqual(self.limits(plan(partial)), {
            "state": "CONDITIONAL", "fixed_window": ["09:20", "09:40"],
            "individual_max_min": {"queue": 20, "control": 20},
        })
        together = dict(partial, queue=20, control=20, fixed="09:40")
        self.assertEqual(check(plan(together))["status"], "MISSED")

    def test_each_duration_at_and_beyond_its_limit(self):
        for fixed in (None, "09:27", "unknown"):
            for field in ("queue", "control", "walk", "visit", "rest"):
                with self.subTest(fixed=fixed, field=field):
                    show = stop(fixed=fixed, **{field: None})
                    bounds = self.limits(plan(show))
                    limit = bounds["individual_max_min"][field]
                    for value, expected in ((limit, "FITS"), (limit + 1, "MISSED")):
                        # With a missing session, choose the earliest feasible start
                        # for this duration by using flexible entry.
                        filled = dict(show, **{field: value})
                        if fixed == "unknown":
                            del filled["fixed"]
                        self.assertEqual(check(plan(filled))["status"], expected)

    def test_missing_opening_hours_and_malformed_inputs(self):
        for field in ("open", "admit_by", "out_by"):
            self.assertEqual(self.limits(plan(stop(fixed="unknown", **{field: None}))),
                             {"state": "UNASSESSED", "missing_clocks": [field]})
        with self.assertRaisesRegex(ValueError, "queue"):
            check(plan(stop(fixed="unknown"), stop("bad", queue=False)), bounds=True)
        for data in (plan(), plan(stop(walk=41))):
            self.assertEqual(check(data, bounds=True), check(data))


class CommandLineTests(unittest.TestCase):
    def run_cli(self, text, *args, script=SCRIPT):
        process = subprocess.run(
            [sys.executable, str(script), *args], input=text, capture_output=True,
            encoding="utf-8", timeout=10,
        )
        self.assertEqual(process.stderr, "")
        return process.returncode, json.loads(process.stdout)

    def test_stdin_exit_codes_and_diagnostics(self):
        for text, code, status, detail in (
            (json.dumps(plan()), 0, "FITS", "09:55"),
            (json.dumps(plan(stop(walk=41))), 1, "MISSED", "hall"),
            (json.dumps(plan(stop(rest=None))), 1, "INCOMPLETE", "hall"),
            (json.dumps(plan(stop(queue=False))), 2, "INVALID", "queue"),
            ('{"date":', 2, "INVALID", "line 1"),
            ('{"date": 1, "date": 2}', 2, "INVALID", "Duplicate"),
            ('{"date": NaN}', 2, "INVALID", "NaN"),
        ):
            with self.subTest(status=status, detail=detail):
                actual, result = self.run_cli(text)
                self.assertEqual((actual, result["status"]), (code, status))
                if status == "INVALID":
                    self.assertIn(detail, result["message"])
                else:
                    self.assertEqual(result.get("end", result.get("at")), detail)

    def test_utf8_file_and_identical_localized_script(self):
        self.assertEqual(RU_SCRIPT.read_bytes(), SCRIPT.read_bytes())
        data = plan(stop("зал"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "plan.json"
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            code, result = self.run_cli("", str(path), script=RU_SCRIPT)
        self.assertEqual(code, 0)
        self.assertEqual(result, check(data))

    def test_timed_ticket_with_unknown_start_is_not_flexible(self):
        for script in (SCRIPT, RU_SCRIPT):
            with self.subTest(script=script):
                # Ready at 09:25. A single minute changes whether we can attend.
                for options, status, code in (
                    ({}, "FITS", 0), ({"fixed": None}, "FITS", 0),
                    ({"fixed": "09:24"}, "MISSED", 1), ({"fixed": "09:25"}, "FITS", 0),
                    ({"fixed": "09:40"}, "FITS", 0), ({"fixed": "09:41"}, "MISSED", 1),
                ):
                    with self.subTest(options=options):
                        actual, result = self.run_cli(json.dumps(plan(stop(**options))), script=script)
                        self.assertEqual((actual, result["status"]), (code, status))
                for changes, missing in (({}, ["fixed"]), ({"queue": None}, ["queue", "fixed"])):
                    data = plan(stop(fixed="unknown", **changes), stop("later"))
                    actual, result = self.run_cli(json.dumps(data), script=script)
                    self.assertEqual((actual, result["status"]), (1, "INCOMPLETE"))
                    self.assertEqual(result["at"], "hall")
                    self.assertEqual(result["rows"], [{"id": "hall", "unknown": missing}])
                    self.assertNotIn("end", result)
                data = plan(stop(fixed="unknown", out_by="09:39"))
                actual, result = self.run_cli(json.dumps(data), script=script)
                self.assertEqual((actual, result["status"]), (2, "INVALID"))

    def test_usage_and_missing_file_are_json_errors(self):
        for args in (("one", "two"), (str(ROOT / "nonexistent.json"),)):
            with self.subTest(args=args):
                code, result = self.run_cli("", *args)
                self.assertEqual((code, result["status"]), (2, "INVALID"))
                self.assertTrue(result["message"])


if __name__ == "__main__":
    unittest.main()
