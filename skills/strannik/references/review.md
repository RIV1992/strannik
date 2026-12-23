# Review and updates

## Share the work

One model can take each role in turn. Split the work when access, methods or criteria differ. A second model’s opinion cannot replace an original source or a field test.

| Role | Receives and hands on | Reasons to send work back |
|---|---|---|
| Commissioning editor | Request → reader, genre, promise, commitments, date and format | Incompatible expectations |
| Researcher | Brief → notes on places, evidence and questions | Nothing to show, many versions of one source |
| Fact-checker | Claims and originals → support, limits and current validity | Wrong date, branch or translation, lack of evidence |
| Route planner | Entrances and hours → connections, times, choices and exits | Missing leg, inaccessible alternative |
| Writer | Verified material → first connected draft | Invented encounter, generic claims in place of local detail |
| Picture editor | Idea and images → selection, sequence, caption and accessible description | Wrong location, premature hint, reference to an absent picture |
| Text editor | Draft → selection, transitions, voice and rhythm | Lost detail, monotony, change of meaning or certainty |
| Tester | Version → expected and observed behaviour, failures | Unreachable door, broken story, wrong link |
| Publishing editor | Whole publication and test record → decision under stated conditions | False connection, unclear rights, risk, unverified critical promise |

## Read the guide in parts

For a guide that combines directions and narrative, run these checks after the first draft. Repeat affected checks after layout. For one caption, brief recommendation or excerpt, test only what was promised.

1. **Without the essay.** Open the practical section halfway through. Find the place, the next choice, any constraint before it and a way out. Repeat after skipping a stop. If a link depends on the story, put the landmark back into the directions.
2. **Without the listings.** Read the story without lists of addresses, prices or opening hours. Keep place and time where they matter to the story. What detail looks different by the end? If the interest vanishes, reconsider the selection or keep the material as a short factual note.
3. **Before the explanation.** Compare headings, captions and accessible descriptions with what visitors have time to notice for themselves. Resolve questions about getting through immediately.
4. **Together.** Bring text, images and map together. What will readers infer about an address, period, causal link or access? Look for evidence supporting that inference. If a source falls through, fix both caption and diagram. Compare with the original to protect the strongest discovery.

### Reading a long draft in parts

If the blocks already have labels or there are many variants, run `scripts/read_guide.py` from the skill folder. For a single page, simply cover part of the layout. Use a temporary JSON array of triples in reading order. Each triple holds the section ID, role and original text as nonempty strings. Keep each section together. Give a return visit a fresh ID. Preserve gaps in the material while labelling it. Keep working labels with the editor.

```json
[
  ["quay","place","Quay"],
  ["quay","route","Walk from the quay to the arch."],
  ["arch","place","Arch"],
  ["arch","title","A mark on the stone"],
  ["arch","route","From the arch, return to the quay the way you came."],
  ["arch","caption","View from the quay, 1932."],
  ["arch","alt","Two dark bands on the stone beneath the arch."],
  ["arch","story","In the old photograph the bands reach the top step."]
]
```

- `python3 scripts/read_guide.py route draft.json --start arch` shows places and directions from the specified section onwards.
- `python3 scripts/read_guide.py story draft.json --skip quay` shows places, headings and prose. Repeat the skip option to omit more sections.
- `python3 scripts/read_guide.py preview draft.json` collects places, headings, captions and accessible descriptions. Compare the result with their actual order of appearance.

Omit the filename to read JSON from standard input. An empty block list means that the section contains none of the selected material. The script only selects existing text. It cannot see images, check layout, judge prose or recalculate the route. Recheck the route after a cut.

## Test the guide

1. Save the version, context and constraints. Record the promise to visitors and the number of required checks before scoring. In an audit, tie each finding to a page, stop, action and testable correction. Separately identify what works and deserves to stay.
2. Vary one condition at a time. Try a late arrival, downpour, moved entrance, closure, ticket restriction, loss of signal or skipping day one. Keep the exercise safe. Check the outcome at the next door and the finish. If an event moves to another day, check what content remains. If the plan requires leaving early, confirm that visitors can do so without disturbing others. Never ask them to hurry. When evidence runs out, state the decision threshold and what remains unknown.
3. Check changed wording, numbers and links across formats. Read from the end of day one, then start afresh on day two. Compare where the last sentence, stop card, map and audio send visitors. Test the fork from both directions. Count clickable areas and unique destinations separately.
4. Give a fixed version to someone unfamiliar with the route. In a safe rehearsal, observe without prompting and intervene as soon as risk arises. Record where intervention was needed. After desk checks alone, leave the actual walk, visibility and visitor response open.
5. Report version, scenario, expectation, finding, evidence, impact, fix, retest, owner and deadline. Apply DRAFT, BLOCK and REVIEW as defined in the main instructions. A proposed owner has yet to accept responsibility.

## Choose measures for the decision

- Share of required critical fields with current evidence. Include unknowns in the denominator. One blocking defect still counts at any percentage.
- Entries without help as a share of attempts, smallest margin before a slot, missed commitments and causes. Keep margins separate. Distinguish calculated minutes from measured times.
- How many visitors pointed out a detail and explained it unaided? Record response count, missing answers and language. Compare recognition of a familiar motif with an independent discovery at a new place.
- To compare work with and without AI, use the same brief, sources and independent assessment. Count editorial labour, cost per accepted stop, rechecks, field corrections and failed attempts.

## Update a version

Tie a complaint or social post to a place and time. Find who owns the affected field and check the primary source. Where there is risk, withdraw the affected promise pending a fresh check. Update dependent entrances, connections, booking constraints, times, copy, maps, audio, translations, offline material and corrections page. Keep a safe exit for people using the old version. Set a deadline based on risk, season and events. Record the retest result and whether the change can be reversed. Never promise background monitoring, publication or contact with third parties.
