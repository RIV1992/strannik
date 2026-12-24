# Door-to-door timing

## Start with constraints

1. Record the local date, party, luggage, start, finish, tickets, opening hours, mealtimes and buffer before departure. Separate commitments from preferences. Check what the ticket time means. It may refer to arrival, purchase, clearing security or the start of a show.
2. Compare a one-way route, a loop and trips from one base. Consider travel time, gradients, fatigue, transfers, cost and ways back. Work backwards from the tightest deadline to the latest departure. Run the day forwards through the return. Compare the smallest margin and how much of the story each option keeps.
3. Check every pair of doors in the direction of travel. Verify travel mode, crossings, obstacles, accessible entrance and return. Find out whether estimates include leaving the gallery, toilets, cloakroom, waiting, security and rest. Count each cost once. Straight-line distance alone cannot establish travel time.
4. Distinguish a fixed slot from the suggested time for a story. Present mutually exclusive options before the fork. Protect rest, meals, accessible travel and the return buffer. Drop optional visits first. Verify the direct link between the remaining stops and recalculate the day.
5. For each relevant disruption (rain, delay, closure, lift failure, fatigue or loss of signal), give an observable trigger, a decision point, what to skip, what to keep and where to rejoin or finish. Test the fallback for the same people under the same disruption, including entry, timing, price and restrictions.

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

- Supply a local *date* (YYYY-MM-DD), an IANA time *zone*, the initial departure time *start* and a nonempty array of *stops* in visit order. Give every visit a unique nonempty string *id*. Of the stop fields shown, only *fixed* is optional. Add the return as a separate final stop.
- Use local times from 00:00 to 23:59 and whole nonnegative minutes for durations. Zero is an explicit assumption. Use *null* for an unknown required time or duration at a stop. A missing required time or duration has the same effect. Only for a flexible start, omit *fixed* or use `"fixed": null`. For a timed session whose start is unknown, use `"fixed": "unknown"`. The calculator returns INCOMPLETE and lists *fixed* as missing. Check the time on the ticket. Until then, give only a conditional estimate.
- Arrival is the previous departure time (or the initial *start*) plus travel time (*walk*). Take the later of arrival and the start of service (*open*). Add *queue* and *control* to get the time the visitor is ready. Both delays apply after opening.
- Clear all checks by *admit_by* and, for a timed session, by *fixed*. Equality counts. If the visitor misses *fixed*, the start has passed. Check the rules for this session separately to determine whether late entry is possible. Never move the start time. Measure the entry margin (*slack_min.entry*) from readiness to the earlier deadline. Add a separate ticket office constraint if needed or check it by hand. The ticket office may close at a different time from last admission.
- After successful entry, the visit begins at *fixed* or, for a flexible start, when the visitor is ready. Add *visit* to that time to get *finish*. Include indoor breaks and the way out in *visit*. Subtract *finish* from the gallery clearance deadline (*out_by*) to get the exit margin (*slack_min.exit*). Departure time (*leave*) is *finish* plus the outside break (*rest*).
- Require *open ≤ admit_by ≤ out_by* and, for timed sessions, *open ≤ fixed ≤ out_by*. Run separate plans for different opening intervals and assumptions. Use a separate timeline with absolute instants for overnight travel, time zone or offset changes, queues before opening and complex entry rules.

### Read the result

The script returns JSON with a *status*. The *rows* array runs through the first gap or miss, inclusive.

| Status | Exit code | Meaning |
|---|---|---|
| FITS | 0 | All supplied windows hold. The *end* field gives the final departure time. |
| MISSED | 1 | The *at* and *missed* fields identify the first failure. A missed entry reports arrival, readiness and a negative entry margin. Tell the visitor when they would be ready and how late that is. Never invent attendance at the missed session. The *day_boundary* flag indicates a day overrun. Times of 24:00 or later serve only as diagnostics. |
| INCOMPLETE | 1 | The *at* field names the stop and *unknown* lists missing fields. Check what the remaining constraints allow. Missing data alone cannot establish that the day is impossible. |
| INVALID | 2 | Read the *message* field. Check format, windows, a change of date or zone at a stop and an offset change that day. The script validates supplied values even alongside *null*. |

With INCOMPLETE, check what the known times already prove. For a 09:24 session, reaching the door at 09:25 with two minutes of screening left means missing the start by at least three minutes, whatever the queue. Arriving at 09:22 works only with no queue.

### What a gap still tells you

Run `python3 scripts/check_day.py --bounds plan.json` for the first incomplete stop. The status stays INCOMPLETE (exit 1). Read *bounds* in that row. The rest of the day remains unchecked.

- **IMPOSSIBLE** gives *constraint* and *short_by_min*. Even with every unknown duration at its lower limit, entry, exit or departure before midnight fails. Name the blocking constraint. Check a shortened route separately.
- **CONDITIONAL** gives the inclusive *fixed_window* for an unknown session or *individual_max_min* for missing durations, or both. Each limit assumes the other missing durations are as short as possible and the session can be chosen if unknown. Never combine these maxima. A 20-minute allowance for either queue or screening may allow only 20 minutes in total. Confirm the actual values and rerun. The window says nothing about available tickets.
- **UNASSESSED** lists *missing_clocks*. Check opening, last admission and clearance times before using this calculation.

For readiness at 14:17, last admission at 14:35, an 18-minute visit and clearance by 14:45 with no outside break, a session can start from 14:17 through 14:27. Last admission limits readiness. It need not limit the start of a show once inside.

In the original two-stop JSON example, leave the first hall at 11:10, set off at 11:20 and clear checks at 11:45. The margins at the show are 15 minutes for entry and 20 for exit. The plan ends at 12:40. Check entry and exit margins separately. Never add margins together. The interval between two clock times gives a window. Only after deducting all costs can you tell how much margin remains. If the second walk is unknown, subtract 5 minutes for security from the 40 minutes until the show. The walk can take at most 35 minutes. At 35 there is no margin for delays. At 36 the show is missed. After a delay, recalculate all affected legs.
