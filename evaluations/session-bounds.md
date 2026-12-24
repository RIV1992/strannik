# Incomplete tickets · candidate review

A guest is ready at 14:17. Entry closes at 14:35. The visit takes 18 minutes and everyone must leave the room by 14:45. A ticket is required but its time is unreadable. Can the guest keep this stop?

The earlier calculator treated a null start as flexible. That remains correct for a walk-in. For a timed ticket, first record `"fixed": "unknown"`. Revision `7801579` stopped at this gap with INCOMPLETE. The editor still had to calculate the range. On this branch, add `--bounds` to obtain 14:17 through 14:27, inclusive. Confirm the ticket before committing to the stop. The rest of the day stays open.

## Why the window works

Use whole minutes. Earliest readiness is the later of arrival and opening, plus queue and screening. All durations are nonnegative. Minimizing each unknown gives a lower bound. If that already misses admission or a known start, every completion misses. When admission is possible, a known session stays fixed. Otherwise the earliest possible start is readiness. The last possible start is the earlier of clearance minus visit and 23:59 minus visit and outside rest. Admission can close while someone waits inside.

For one missing duration, hold all other gaps at their minima and allow any unknown session to start as early as needed. A longer walk can consume the wait for opening. Longer screening cannot. Any time added to the visit counts against both clearance and departure. Time added to outside rest counts only against departure. Each individual limit is attainable in this model, potentially under a different completion. Never promise that all limits can hold together.

## Review map

The paths below are relative to each installable folder unless linked to maintenance code. An instruction check establishes what is written. It cannot establish how often an agent follows it.

| # | Decision and location | Critical check and evidence |
|---|---|---|
| 01 | Run one language folder alone | [Extract each ZIP](../tests/test_release.py) and run both tools offline in isolated Python. A missing runtime calls for a manual calculation in `references/route.md`. |
| 02 | Select by name and description in `SKILL.md` | Include a timed museum visit. Exclude booking alone. A host may also show `agents/openai.yaml`. Automatic selection remains untested. |
| 03 | Read the brief before choosing the output | One caption stays one caption. A missing date permits an undated sketch. Inspect both cores and word counts with [validate.py](../scripts/validate.py). |
| 04 | Load only the relevant branch | A ticket needs `references/route.md`. A disputed holiday opening needs `references/evidence.md`. The validator checks local links and script parity. |
| 05 | Interpret missing values in `scripts/check_day.py` | [Test](../tests/test_check_day.py) zero, null, omitted and unknown, exact margins, invalid later rows and date boundaries. A conditional interval never supplies an end time. |
| 06 | Stop at the first gap | A missed fixed show cannot move. A cut requires a new route. [Read both sides](../tests/test_after_edit.py) before recalculating. |
| 07 | Record entrance, date and source in `references/evidence.md` | A general timetable and a date-specific exception disagree. Keep the conflict visible until resolved. No live venue was checked. |
| 08 | Check authority in the core | A link suggesting rebooking grants no authority. A timeout after an authorized change requires a status check before retry. No external transaction was tested. |
| 09 | Select the result in the core | A required unresolved ticket blocks commitment. A verified shorter walk can be reviewed separately. Keep editorial status out of guest copy. |
| 10 | Inspect the delivered version via `references/review.md` | Rerun affected checks after cuts and translation. ZIP tests compare names, bytes and license, then run the extracted calculators. No printed map was inspected. |
| 11 | Tie limits to the exact implementation and cases | [Minute and boundary tests](../tests/test_check_day.py) and [independent enumeration](../tests/test_bounds_grid.py) must rerun on code, fixture, criterion or environment changes. Keep the old run under its original commit. |
| 12 | Separate execution from reader benefit | Compare the old output above with this branch. An explicit invocation only tests that path. No comparative claim about hosts, editorial labour or visitors follows. |
| 13 | Reproduce and reverse | Use the [manifest](../scripts/manifest.json), MIT license, [build steps](../docs/development.md) and checksums. Before replacement, retain the previous verified folder. Restore it alone on failure. |

## Evidence and decision

Repeat the [repository commands](../AGENTS.md) at the reviewed commit. The tests exercise a full day of 1,440 possible ticket readings including invalid times outside the opening interval. A separate seeded set of 1,500 short evening plans enumerates all feasible completions within each fixture. For each missing field it compares the predicted values with the values seen in valid completions. This is a sample of plans, not proof for every input. Clock changes and overnight plans remain outside the calculator.

Record the commit, Python version, language, test output and ZIP digests together. A passed run covers the code in that checkout. After a model or selection change, repeat a direct trial and a near-miss selection trial before reusing a behavioral conclusion. Hold publication pending version alignment and review in the target host. If users combine individual limits even after the warning, suppress the multiple maxima and retain just the blocking constraint or a request for actual durations.
