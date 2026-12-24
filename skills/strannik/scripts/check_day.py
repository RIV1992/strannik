#!/usr/bin/env python3
"""Check an ordered itinerary for one fixed-offset local date, offline."""

import datetime as dt
import json
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

REQUIRED = ("walk", "open", "queue", "control", "admit_by", "visit", "out_by", "rest")
CLOCK_FIELDS = {"open", "admit_by", "out_by", "fixed"}
MINUTES_PER_DAY = 24 * 60


def minute(value: object, field: str = "time") -> int:
    """Parse a local clock reading as minutes since midnight."""
    if not isinstance(value, str) or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise ValueError(f"{field} must be HH:MM in the range 00:00–23:59")
    return int(value[:2]) * 60 + int(value[3:])


def clock(minutes: int) -> str:
    """Keep hours >= 24 visible in failure diagnostics instead of wrapping."""
    return f"{minutes // 60:02}:{minutes % 60:02}"


def number(value: object, field: str = "duration") -> int:
    """Accept whole minutes including zero, excluding JSON booleans."""
    if type(value) is not int or value < 0:
        raise ValueError(f"{field} must be a nonnegative integer in minutes")
    return value


def validate_day(date: object, zone: object) -> None:
    """Reject dates where local clock arithmetic can skip or repeat time."""
    if not isinstance(date, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
        raise ValueError("date must be YYYY-MM-DD")
    try:
        day = dt.date.fromisoformat(date)
    except ValueError as exc:
        raise ValueError("date must be a valid calendar date") from exc
    if not isinstance(zone, str) or not zone.strip():
        raise ValueError("zone must be an IANA time zone name")
    try:
        tz = ZoneInfo(zone)
    except (ZoneInfoNotFoundError, ValueError, OSError) as exc:
        raise ValueError("zone is invalid or missing from the local time zone database") from exc

    # Compare both sides of any midnight gap or fold, including a skipped date.
    first = dt.datetime.combine(day, dt.time.min, tz)
    last = dt.datetime.combine(day, dt.time.max, tz).replace(fold=1)
    if first.utcoffset() != last.utcoffset():
        raise ValueError("UTC offset changes on this local date. Use absolute instants.")


def parse_stops(plan: dict) -> dict[str, dict[str, int | None]]:
    """Validate all supplied fields before evaluating stops in input order."""
    stops = plan.get("stops")
    if not isinstance(stops, list) or not stops:
        raise ValueError("stops must be a nonempty array")

    parsed = {}
    for index, stop in enumerate(stops):
        path = f"stops[{index}]"
        if not isinstance(stop, dict):
            raise ValueError(f"{path} must be an object")
        key = stop.get("id")
        if not isinstance(key, str) or not key.strip() or key in parsed:
            raise ValueError(f"{path}.id must be a unique nonempty string")
        for field in ("date", "zone"):
            if field in stop and stop[field] != plan[field]:
                raise ValueError(f"{path}.{field} differs from the plan. Use absolute instants.")

        values = {}
        for field in (*REQUIRED, "fixed"):
            # Keep JSON null flexible for existing plans. Only a declared
            # timed session with an unknown start needs a missing fixed field.
            if field == "fixed" and stop.get(field) == "unknown":
                values[field] = None
            elif stop.get(field) is not None:
                parse = minute if field in CLOCK_FIELDS else number
                values[field] = parse(stop[field], f"{path}.{field}")

        # Admission can close before a fixed session starts. Check each separately.
        for middle in ("admit_by", "fixed"):
            times = [values[k] for k in ("open", middle, "out_by") if values.get(k) is not None]
            if times != sorted(times):
                raise ValueError(f"{path} requires open <= {middle} <= out_by")
        parsed[key] = values
    return parsed


def stop_bounds(cursor: int, stop: dict[str, int | None]) -> dict:
    """Project this stop's constraints onto each missing duration or session time."""
    missing = [k for k in ("open", "admit_by", "out_by") if k not in stop]
    if missing:
        return {"state": "UNASSESSED", "missing_clocks": missing}

    # All durations are nonnegative. Minimizing each unknown gives a lower
    # bound, never a schedule. Any extra duration can only tighten a limit.
    delays = stop.get("queue", 0) + stop.get("control", 0)
    ready = max(cursor + stop.get("walk", 0), stop["open"]) + delays
    fixed = stop.get("fixed")
    deadline = stop["admit_by"] if fixed is None else min(stop["admit_by"], fixed)
    if ready > deadline:
        return {"state": "IMPOSSIBLE", "constraint": "entry", "short_by_min": ready - deadline}

    # A known session keeps its start. With an unknown session the earliest
    # possible start equals readiness, even if admission closes before the show.
    start = ready if fixed is None else fixed
    finish = start + stop.get("visit", 0)
    leave = finish + stop.get("rest", 0)
    exit_room = stop["out_by"] - finish
    day_room = MINUTES_PER_DAY - 1 - leave
    if exit_room < 0:
        return {"state": "IMPOSSIBLE", "constraint": "exit", "short_by_min": -exit_room}
    if day_room < 0:
        return {"state": "IMPOSSIBLE", "constraint": "day_boundary", "short_by_min": -day_room}

    result = {"state": "CONDITIONAL"}
    start_room = min(exit_room, day_room)
    if fixed is None:
        latest = start + start_room
        deadline = min(deadline, latest)
        if "fixed" in stop:
            result["fixed_window"] = [clock(start), clock(latest)]

    # A longer walk may consume waiting time before opening. Queue and
    # screening cannot. Each maximum holds with all OTHER gaps minimized.
    limits = {
        "walk": deadline - delays - cursor,
        "queue": deadline - ready,
        "control": deadline - ready,
        "visit": start_room,
        "rest": day_room,
    }
    missing_limits = {k: v for k, v in limits.items() if k not in stop}
    if missing_limits:
        result["individual_max_min"] = missing_limits
    return result


def check(plan: object, *, bounds: bool = False) -> dict:
    """Return a schedule up to the first gap or miss. Raise ValueError for invalid input."""
    if not isinstance(plan, dict):
        raise ValueError("Expected one plan object")
    validate_day(plan.get("date"), plan.get("zone"))
    cursor = minute(plan.get("start"), "start")
    stops = parse_stops(plan)
    result = {"date": plan["date"], "zone": plan["zone"], "rows": []}

    for key, stop in stops.items():
        row = {"id": key}
        result["rows"].append(row)
        unknown = [field for field in REQUIRED if field not in stop]
        if "fixed" in stop and stop["fixed"] is None:
            unknown.append("fixed")
        if unknown:
            row["unknown"] = unknown
            if bounds:
                row["bounds"] = stop_bounds(cursor, stop)
            return dict(result, status="INCOMPLETE", at=key)

        arrival = cursor + stop["walk"]
        ready = max(arrival, stop["open"]) + stop["queue"] + stop["control"]
        fixed = stop.get("fixed")
        deadline = stop["admit_by"] if fixed is None else min(stop["admit_by"], fixed)
        slack = {"entry": deadline - ready}
        row.update(arrival=clock(arrival), ready=clock(ready), slack_min=slack)

        missed = []
        if ready > deadline:
            # There is no session to shift forward after missing entry.
            missed.append("entry")
            cursor = ready
        else:
            start = ready if fixed is None else fixed
            finish = start + stop["visit"]
            cursor = finish + stop["rest"]
            row.update(start=clock(start), finish=clock(finish), leave=clock(cursor))
            slack["exit"] = stop["out_by"] - finish
            if slack["exit"] < 0:
                missed.append("exit")
        if cursor >= MINUTES_PER_DAY:
            missed.append("day_boundary")
        if missed:
            row["missed"] = missed
            return dict(result, status="MISSED", at=key)

    return dict(result, status="FITS", end=clock(cursor))


def unique_fields(pairs: list[tuple[str, object]]) -> dict:
    """Reject duplicate keys so one assumption cannot silently replace another."""
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"Duplicate JSON field {key!r}")
        fields[key] = value
    return fields


def invalid_constant(token: str) -> None:
    """Reject the nonstandard NaN and Infinity tokens accepted by json.loads."""
    raise ValueError(f"Invalid JSON number {token}")


def main(args: list[str]) -> int:
    """Read one UTF-8 JSON plan from a path or stdin and emit one JSON result."""
    try:
        bounds = args[:1] == ["--bounds"]
        if bounds:
            args = args[1:]
        if len(args) > 1:
            raise ValueError("Usage: check_day.py [--bounds] [plan.json]")
        raw = Path(args[0]).read_bytes() if args else sys.stdin.buffer.read()
        plan = json.loads(
            raw.decode("utf-8"), object_pairs_hook=unique_fields, parse_constant=invalid_constant
        )
        result = check(plan, bounds=bounds)
        output = json.dumps(result, ensure_ascii=False, indent=2).encode("utf-8")
    except (ValueError, OSError, RecursionError, OverflowError) as exc:
        print(json.dumps({"status": "INVALID", "message": str(exc)}))
        return 2
    sys.stdout.buffer.write(output + b"\n")
    return 0 if result["status"] == "FITS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
