"""Check the two reading lines and the published walk in both packages."""

import json
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples/strannik"
FOLDERS = runpy.run_path(str(ROOT / "scripts/validate.py"))["FOLDERS"]


def run_script(folder, script, *args, data="", code=0):
    process = subprocess.run(
        [sys.executable, "-B", ROOT / folder / "scripts" / script, *args],
        input=data, encoding="utf-8", capture_output=True, timeout=10,
    )
    if process.returncode != code:
        raise AssertionError((process.returncode, process.stderr, process.stdout))
    return process


class ReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readers = {
            lang: runpy.run_path(str(ROOT / folder / "scripts/read_guide.py"))["read_view"]
            for lang, folder in FOLDERS.items()
        }

    def test_exact_roles_order_and_verbatim_text(self):
        draft = [
            ["A", "place", "Quai"],
            ["A", "title", "Au matin"],
            ["A", "story", "Un trait."],
            ["A", "route", "  Vers le pont.\n"],
            ["A", "caption", "1932"],
            ["A", "story", "Une ombre."],
            ["A", "alt", "Deux lignes"],
            ["A", "route", "Retour."],
        ]
        for lang, read in self.readers.items():
            for view, indices in (
                ("route", [0, 3, 7]), ("story", [0, 1, 2, 5]), ("preview", [0, 1, 4, 6]),
            ):
                with self.subTest(lang=lang, view=view):
                    expected = [draft[i][1:] for i in indices]
                    self.assertEqual(read(draft, view), [{"section": "A", "blocks": expected}])

    def test_skip_preserves_the_gap_for_editorial_review(self):
        # A stale direction to B must remain visible after omitting B.
        draft = [
            ["A", "route", "Go to B."], ["B", "route", "Go to C."],
            ["C", "story", "Evening."], ["D", "route", "Back to A."],
        ]
        for lang, read in self.readers.items():
            with self.subTest(lang=lang):
                self.assertEqual(read(draft, "route", skip=["B", "D"]), [
                    {"section": "A", "blocks": [["route", "Go to B."]]},
                    {"section": "C", "blocks": []},
                ])
                self.assertEqual(read(draft, "route", start="B", skip=["C"]), [
                    {"section": "B", "blocks": [["route", "Go to C."]]},
                    {"section": "D", "blocks": [["route", "Back to A."]]},
                ])

    def test_ambiguous_or_empty_selections_fail(self):
        draft = [["A", "place", "A"], ["B", "place", "B"]]
        for lang, read in self.readers.items():
            for selection in (
                {"start": "X"}, {"skip": ["X"]}, {"skip": ["A", "B"]},
                {"start": "B", "skip": ["B"]},
            ):
                with self.subTest(lang=lang, selection=selection), self.assertRaises(ValueError):
                    read(draft, "route", **selection)
            with self.subTest(lang=lang), self.assertRaises(ValueError):
                read(draft, "unknown")

    def test_malformed_blocks_fail_even_in_hidden_or_skipped_sections(self):
        first = ["A", "place", "A"]
        second = ["B", "story", "B"]
        for lang, read in self.readers.items():
            for invalid in (
                [], {}, [first, second, first], [first, ["B", "story"]],
                [first, ["B", "story", " "]], [first, ["B", "story", 42]],
                [first, [" B", "place", "B"]], [first, ["B\nC", "story", "D"]],
                [first, ["B", "unknown", "B"]], [first, ["B", "story", "\ud800"]],
            ):
                with self.subTest(lang=lang, invalid=invalid), self.assertRaises(ValueError):
                    read(invalid, "route")
            with self.subTest(lang=lang), self.assertRaises(ValueError):
                read([first, ["B", "story", ""]], "route", skip=["B"])

    def test_stdin_repeated_skips_and_invalid_json(self):
        draft = [["A", "place", "A"], ["B", "story", "Сосна"], ["C", "route", "C"]]
        for lang, folder in FOLDERS.items():
            with self.subTest(lang=lang):
                ok = run_script(folder, "read_guide.py", "story", "--skip", "A", "--skip", "C",
                                data=json.dumps(draft, ensure_ascii=False))
                self.assertEqual(json.loads(ok.stdout), [
                    {"section": "B", "blocks": [["story", "Сосна"]]},
                ])
                bad = run_script(folder, "read_guide.py", "route", data="[", code=2)
                self.assertEqual(bad.stdout, "")
                self.assertTrue(bad.stderr)

    def test_resume_from_the_garden_without_the_reveal(self):
        for lang, folder in FOLDERS.items():
            with self.subTest(lang=lang):
                path = EXAMPLES / f"guide.{lang}.json"
                raw = json.loads(path.read_text(encoding="utf-8"))
                expected = [[role, text] for section, role, text in raw
                            if section == "garden" and role in {"place", "route"}]
                result = run_script(folder, "read_guide.py", "route", path, "--start", "garden")
                self.assertEqual(json.loads(result.stdout), [
                    {"section": "garden", "blocks": expected},
                ])
                directions = " ".join(text for role, text in expected if role == "route")
                for time in ("15:43", "15:55"):
                    self.assertIn(time, directions)


class WalkTests(unittest.TestCase):
    def test_early_start_keeps_the_return_buffer(self):
        for lang, folder in FOLDERS.items():
            with self.subTest(lang=lang):
                result = run_script(folder, "check_day.py", EXAMPLES / "1520.json")
                plan = json.loads(result.stdout)
                self.assertEqual((plan["status"], plan["end"]), ("FITS", "15:55"))
                garden, fountain = plan["rows"]
                self.assertEqual((garden["arrival"], garden["leave"]), ("15:32", "15:43"))
                self.assertEqual(fountain["slack_min"]["entry"], 0)

    def test_late_start_misses_the_buffer_by_four_minutes(self):
        for lang, folder in FOLDERS.items():
            with self.subTest(lang=lang):
                result = run_script(folder, "check_day.py", EXAMPLES / "1530.json", code=1)
                plan = json.loads(result.stdout)
                self.assertEqual((plan["status"], plan["at"]), ("MISSED", "fountain"))
                garden, fountain = plan["rows"]
                self.assertEqual((garden["arrival"], garden["leave"]), ("15:42", "15:47"))
                self.assertEqual((fountain["arrival"], fountain["slack_min"]["entry"]), ("15:59", -4))
                self.assertNotIn("end", plan)


class CutTests(unittest.TestCase):
    draft = [
        ["A", "route", "Arrival."], ["A", "story", "Private observation."],
        ["A", "route", "Take the path to B."],
        ["B", "place", "Workshop"], ["C", "route", "Leave this stop."],
        ["D", "place", "Pier"], ["D", "route", "From C, turn left."],
        ["D", "route", "Continue towards E."],
        ["E", "story", "Look up."], ["F", "place", "Square"],
    ]

    def test_group_adjacent_cuts_and_keep_exact_directions(self):
        for folder in FOLDERS.values():
            result = run_script(folder, "read_guide.py", "route", "--joins",
                                "--skip", "E", "--skip", "C", "--skip", "B",
                                data=json.dumps(self.draft))
            self.assertEqual(json.loads(result.stdout), [
                {"before": {"section": "A", "route": "Take the path to B."},
                 "skipped": ["B", "C"],
                 "after": {"section": "D", "route": "From C, turn left."}},
                {"before": {"section": "D", "route": "Continue towards E."},
                 "skipped": ["E"], "after": {"section": "F", "route": None}},
            ])

    def test_start_and_end_cuts(self):
        for folder in FOLDERS.values():
            joins = runpy.run_path(str(ROOT / folder / "scripts/read_guide.py"))["review_joins"]
            left, right = joins(self.draft, ["A", "E", "F"])
            self.assertIsNone(left["before"])
            self.assertEqual(left["after"], {"section": "B", "route": None})
            self.assertEqual(right["before"]["section"], "D")
            self.assertIsNone(right["after"])
            for bad in ([], ["missing"], list("ABCDEF"), ["B", "missing"]):
                with self.assertRaises(ValueError):
                    joins(self.draft, bad)

    def test_no_implicit_or_ambiguous_cut_mode(self):
        for folder in FOLDERS.values():
            for args in (["route"], ["story", "--skip", "A"],
                         ["route", "--start", "D", "--skip", "E"]):
                result = run_script(folder, "read_guide.py", *args, "--joins",
                                    data=json.dumps(self.draft), code=2)
                self.assertIn("--joins", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_skipping_garden_exposes_stale_fountain_instruction(self):
        for lang, folder in FOLDERS.items():
            source = EXAMPLES / f"guide.{lang}.json"
            draft = json.loads(source.read_text(encoding="utf-8"))
            result = run_script(folder, "read_guide.py", "route", source,
                                "--skip", "garden", "--joins")
            self.assertEqual(json.loads(result.stdout), [{
                "before": {"section": "fountain", "route": draft[1][2]},
                "skipped": ["garden"], "after": None,
            }])



if __name__ == "__main__":
    unittest.main()
