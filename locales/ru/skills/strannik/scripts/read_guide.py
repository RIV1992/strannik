#!/usr/bin/env python3
"""Read one layer of an ordered guide draft without rewriting its content."""

import argparse
import json
import sys
from pathlib import Path


VIEWS = {
    "route": {"place", "route"},
    "story": {"place", "title", "story"},
    "preview": {"place", "title", "caption", "alt"},
}
ROLES = set().union(*VIEWS.values())


def read_view(blocks, view, start=None, skip=()):
    """Select [section, role, text] blocks in source order. IDs are local labels."""
    if view not in VIEWS:
        raise ValueError(f"Unknown view: {view}")
    if not isinstance(blocks, list) or not blocks:
        raise ValueError("Expected a nonempty array of [section, role, text] blocks")
    sections = {}
    previous = None
    for i, block in enumerate(blocks, 1):
        if (not isinstance(block, list) or len(block) != 3 or
                not all(isinstance(s, str) and s.strip() for s in block)):
            raise ValueError(f"Block {i}: expected three nonempty strings")
        section, role, text = block
        text.encode("utf-8")  # Reject unpaired surrogates, even in a hidden layer.
        if section != section.strip() or not section.isprintable():
            raise ValueError(f"Block {i}: use a single clean section ID")
        if role not in ROLES:
            raise ValueError(f"Block {i}: unknown role, expected one of {sorted(ROLES)}")
        if section != previous:
            if section in sections:
                raise ValueError(f"Block {i}: keep each section together or use a new ID")
            sections[section] = []
            previous = section
        if role in VIEWS[view]:
            sections[section].append([role, text])

    ids = list(sections)
    first = start if start is not None else ids[0]
    omitted = set(skip)
    if first not in sections or not omitted.issubset(sections):
        raise ValueError("Unknown starting or skipped section")
    if start in omitted:
        raise ValueError("Cannot skip the requested starting section")
    kept = [key for key in ids[ids.index(first):] if key not in omitted]
    if not kept:
        raise ValueError("No sections remain after selection")
    return [{"section": key, "blocks": sections[key]} for key in kept]


def review_joins(blocks, skip, *, nearest=False):
    """Return immediate neighbours, optionally looking past sections without directions."""
    sections = read_view(blocks, "route")
    omitted = set(skip)
    ids = {row["section"] for row in sections}
    if not omitted or not omitted < ids:
        raise ValueError("Skip at least one known section and keep at least one")

    def edge(row, last=False):
        if row is None:
            return None
        parts = reversed(row["blocks"]) if last else row["blocks"]
        command = next((text for role, text in parts if role == "route"), None)
        return {"section": row["section"], "route": command}

    joins = []
    previous = None
    skipped = []
    for row in sections + [None]:
        if row is not None and row["section"] in omitted:
            skipped.append(row["section"])
            continue
        if skipped:
            joins.append({"before": edge(previous, last=True), "skipped": skipped,
                          "after": edge(row)})
            skipped = []
        previous = row
    if nearest:
        # Scan in both directions. A single cut can span many sections, so
        # remember one cue per cut, not one per omitted section.
        def cues(rows, *, last):
            current = None
            in_cut = False
            for row in rows:
                if row["section"] in omitted:
                    if not in_cut:
                        yield current
                    in_cut = True
                    continue
                in_cut = False
                candidate = edge(row, last=last)
                if candidate["route"] is not None:
                    current = candidate

        for join, cue in zip(joins, cues(sections, last=True), strict=True):
            join["nearest_before"] = cue
        for join, cue in zip(reversed(joins), cues(reversed(sections), last=False), strict=True):
            join["nearest_after"] = cue
    return joins


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", choices=sorted(VIEWS))
    parser.add_argument("file", nargs="?", help="UTF-8 JSON file, default stdin")
    parser.add_argument("--start", help="Start at this section, inclusive")
    parser.add_argument("--skip", action="append", default=[], help="Omit a section, repeatable")
    parser.add_argument("--joins", action="store_true",
                        help="Show route instructions around each cut for manual review")
    parser.add_argument("--nearest", action="store_true",
                        help="Also include nearest surviving route cues on both sides of each cut")
    args = parser.parse_args()
    if args.nearest and not args.joins:
        parser.error("--nearest requires --joins")
    if args.joins and (args.view != "route" or args.start is not None or not args.skip):
        parser.error("--joins requires route and --skip, without --start")
    try:
        raw = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.buffer.read().decode("utf-8")
        blocks = json.loads(raw)
        result = (review_joins(blocks, args.skip, nearest=args.nearest) if args.joins else
                  read_view(blocks, args.view, args.start, args.skip))
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
