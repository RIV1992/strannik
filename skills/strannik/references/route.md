# Door-to-door timing

## Start with constraints

1. Record the local date, party, luggage, start, finish, meals and buffer before departure. Separate commitments from preferences. Check what the ticket time means. It may refer to arrival, purchase, clearing security or the start of a show.
2. Compare a one-way route, a loop and trips from one base. Consider travel time, gradients, fatigue, transfers, cost and ways back. Work backwards from the tightest deadline to the latest departure. Run the day forwards through the return. Compare the smallest margin and how much of the story each option keeps.
3. Check every pair of doors in the direction of travel. Verify travel mode, crossings, obstacles, accessible entrance and return. Find out whether estimates include leaving the gallery, toilets, cloakroom, waiting, security and rest. Count each cost once. Straight-line distance alone cannot establish travel time.
4. Present alternatives before the fork. Protect rest, meals, accessible travel and the return buffer. Drop optional visits first. Verify the direct link between the remaining stops and recalculate the day.
5. For rain, delay, closure, lift failure, fatigue or loss of signal, give an observable trigger, a decision point, what to skip, what to keep and where to rejoin or finish. Test the fallback for the same people under the same disruption, including entry, timing, price and restrictions.

## Check the arithmetic

For one day with a constant UTC offset, use Python 3.11+ and the IANA time zone database. Supply one UTF-8 JSON object with unique keys. From the skill directory run `python3 scripts/check_day.py plan.json` or omit the filename and supply JSON on standard input. If the script is unavailable, show the calculation by hand. The script checks arithmetic. Verify schedules, durations, distances, ages, ticket eligibility and accessibility separately. Omit personal data.

This example uses fictional times and durations.

```json
{"date":"2026-09-10","zone":"Europe/Paris","start":"10:00","stops":[
  {"id":"hall","walk":30,"open":"09:00","queue":15,"control":5,
   "admit_by":"11:10","visit":20,"out_by":"12:30","rest":10},
  {"id":"show","walk":20,"open":"11:00","queue":0,"control":5,
   "admit_by":"12:00","fixed":"12:00","visit":40,"out_by":"13:00","rest":0}
]}
```

### Inputs and calculations

- The root object requires `date` in `YYYY-MM-DD` format, IANA `zone`, departure time `start` and a nonempty `stops` array in visit order. Give each visit a unique nonempty string `id`. Of the stop fields shown, only `fixed` is optional. Add the return as a separate final stop.
- Use local times from `00:00` to `23:59` and whole nonnegative minutes for durations. Zero is an explicit assumption. Use `null` for an unknown required time or duration at a stop. A missing required time or duration has the same effect. Omit `fixed` or set it to `null` for a flexible start.
- Add travel time `walk` to the previous `leave` or the initial `start` to get `arrival`. Take the later of arrival and opening time `open`, then add `queue` and `control` to get `ready`.
- Clear all checks by `admit_by` and by the session start `fixed` if present. Equality counts. Measure `slack_min.entry` from readiness to the earlier deadline. Check the ticket office deadline separately.
- After successful entry, the row’s `start` is `fixed` or, for a flexible start, `ready`. Include indoor breaks and the way out in `visit`. Add `visit` to the start to get `finish`. Subtract `finish` from the exit deadline `out_by` to get `slack_min.exit`. The outside break `rest` affects only departure `leave`.
- Require `open ≤ admit_by ≤ out_by` and, for timed sessions, `open ≤ fixed ≤ out_by`. Run separate plans for different opening intervals and assumptions. Use a separate timeline with absolute instants for overnight travel, time zone or offset changes, queues before opening and complex entry rules.

### Read the result

The script returns JSON with a `status`. The `rows` array runs through the first gap or miss, inclusive.

| Status | Exit code | Meaning |
|---|---|---|
| `FITS` | 0 | All supplied windows hold. `end` is the final departure time. |
| `MISSED` | 1 | `at` and `missed` identify the first failure. A missed entry reports arrival, readiness and a negative entry margin. Keep the original session time. `day_boundary` flags a day overrun. Times of 24:00 or later serve only as diagnostics. |
| `INCOMPLETE` | 1 | `at` names the stop and `unknown` lists missing fields. Calculate the maximum time available for the missing activity. |
| `INVALID` | 2 | Read `message`. Check format, windows, a change of date or zone at a stop and an offset change that day. The script validates supplied values even alongside `null`. |

In the example, leave the first hall at 11:10, set off at 11:20 and clear checks at 11:45. The margins are 15 minutes for entry and 20 for exit. The plan ends at 12:40. Never add margins together. If the second walk is unknown, subtract 5 minutes for security from the 40 minutes until the show. The walk can take at most 35 minutes. At 35 there is no margin. At 36 the show is missed. After a delay, recalculate all affected legs.
