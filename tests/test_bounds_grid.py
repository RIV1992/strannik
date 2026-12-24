"""Enumerate completions independently of the calculator's entry and exit code."""

import itertools
import random
import runpy
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/strannik/scripts/check_day.py"
stop_bounds = runpy.run_path(str(SCRIPT))["stop_bounds"]


def completions(cursor, stop, gaps):
    # The earliest departure in this fixture is 23:53. No duration over
    # six minutes can fit. Include seven as a negative control.
    for values in itertools.product(range(8), repeat=len(gaps)):
        visit = dict(stop, **dict(zip(gaps, values)))
        ready = max(cursor + visit["walk"], visit["open"]) + visit["queue"] + visit["control"]
        starts = [visit.get("fixed", ready)]
        if starts == [None]:
            starts = range(visit["open"], visit["out_by"] + 1)
        for start in starts:
            finish = start + visit["visit"]
            if (ready <= visit["admit_by"] and ready <= start and
                    finish <= visit["out_by"] and finish + visit["rest"] < 1440):
                yield start, values


def clock(value):
    return f"{value // 60:02}:{value % 60:02}"


class CompletionTests(unittest.TestCase):
    def test_bounds_cover_exactly_the_feasible_values_of_each_missing_field(self):
        randomizer = random.Random(243)
        fields = ("walk", "queue", "control", "visit", "rest")
        for _ in range(500):
            cursor = randomizer.randrange(1433, 1440)
            opening, admission, closing = sorted(randomizer.choices(range(1433, 1440), k=3))
            base = dict(open=opening, admit_by=admission, out_by=closing)
            base.update({k: randomizer.choice([0, 1, 2]) for k in fields})
            gaps = randomizer.sample(fields, randomizer.randrange(1, 4))
            for key in gaps:
                del base[key]
            for extra in ({}, {"fixed": None}, {"fixed": randomizer.randint(opening, closing)}):
                stop = dict(base, **extra)
                with self.subTest(cursor=cursor, stop=stop):
                    result = stop_bounds(cursor, stop)
                    feasible = list(completions(cursor, stop, gaps))
                    if not feasible:
                        self.assertEqual(result["state"], "IMPOSSIBLE")
                        continue
                    self.assertEqual(result["state"], "CONDITIONAL")
                    for i, key in enumerate(gaps):
                        limit = result["individual_max_min"][key]
                        self.assertEqual(set(range(limit + 1)), {v[i] for t, v in feasible})
                    if extra == {"fixed": None}:
                        first, last = result["fixed_window"]
                        self.assertEqual({clock(t) for t, _ in feasible},
                                         {clock(t) for t in range(1433, 1440)
                                          if first <= clock(t) <= last})
