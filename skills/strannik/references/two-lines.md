# Two lines on the same page

The green line gets you there. The terracotta line gives you a reason to go.

## Where they meet

Choose a stop. Where can the reader pause, what can they notice from there, and when must they leave? Make the onward journey clear first. Allow time to look. If the feature is out of sight, move the viewpoint or offer an accessible reproduction. Say exactly what is visible. A photograph in a book is no guarantee of a view on the street.

Imagine a pier with an old photograph showing steps and a waterline.

> **Route.** Leave the pier at 11:10 and retrace your steps to the square.
>
> **Look.** How many steps lead down to the water? In the old photograph the top step is easy to find. Look for the bottom ones underwater.

Resist explaining the difference by tides, drought or construction without evidence. Check that the steps can actually be seen in the photograph. With a minute to spare, move the photograph to the next page. Keep the departure time in sight.

## How to draw them

- **Route** uses a solid green line (#105D57), direction and a written instruction. Only trace verified geometry on a map. Otherwise give a sequence in words or clearly label a schematic.
- **Look** uses a short dashed terracotta line (#A43C20) linking a stop to a detail, caption or passage in the margin. Give it no arrowhead on a map. Never use it to connect stops. Label any alternate route explicitly.
- Check print in monochrome. On a phone, keep the next choice, deadline and exit visible when the story is closed. In audio, give those details in their own sentence before a pause. Never rely on colour alone. Plain prose can do without a legend. Respect existing wayfinding at the site.
- Run the [separate readings](review.md) before and after layout. Never conceal access information for dramatic effect or withhold visual evidence from a blind reader.

## When a stop disappears

Suppose the walk goes from the pier to an arch and on to a square. Cut the arch. If the pier still says “Walk to the arch”, that is where the reader will go. Read the last direction before the cut and the first one after it. Check the new leg, entrance, timing and access. Repair both passages, the map and any dependent references. Never assume a straight shortcut works. A cut at either end calls for a new start or exit.

For the [sample draft](review.md), run `python3 scripts/read_guide.py route draft.json --skip arch --joins` inside the skill folder. Repeat `--skip` for several stops. Do not combine this mode with `--start`. You get the neighbouring directions for each continuous cut. A null side marks the edge of the walk. A null instruction inside a section means it has no directions. Check other lines too. The script cannot assess meaning or find a detour.

If a neighbouring section has no route instruction, repeat the check with `--joins --nearest`. The two additional fields `nearest_before` and `nearest_after` give the last surviving route instruction before the cut and the first one after it. They ignore all skipped sections. A null value means no route instruction remains on that side. Read the entire shortened route too. A more distant cue may still need an edit.

Ask how a reader now knows what the next paragraph assumes. Move an observation to where it is still possible or let it go. Recalculate the [journey to the finish](route.md).
