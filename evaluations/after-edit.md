# Local evaluation · 23 December 2026

Start with the [synthetic mill example](../examples/after-edit.md). Change the first direction to “Cross the footbridge now.” Leave the story in place and cut the crossing and the shed. With 0.2.0 both drafts return the same immediate joins. In 0.3.0 the optional nearest direction differs. Both results are expected. The editor must choose which version is usable.

The [tests](../tests/test_after_edit.py) exercise both packages, the unchanged view, first and last surviving commands, two cuts, missing commands on both sides, the command line and version history. They cannot certify geography or semantic correctness.

A separate Russian desk study used 18 synthetic tasks, two sets of generated answers and two independent blind model readings. Both readers preferred the baseline in three pairs, judged thirteen tied and disagreed twice. The second condition included four extra paragraphs on route cuts, cropping, admission and object identity. These additions did not show a clear advantage and are excluded from the release. This was not a comparison of the released product with the final code.

In separate English and Russian desk trials on an earlier candidate, the editor selected the new command for a fictional missing crossing. Neither response treated the output as a verified detour. The exercise used no actual visitors or live itinerary.

Two Russian tasks then compared 0.2.0 with the 0.3.0 candidate. Two blind model readings of each pair favoured the candidate for the family walk and the baseline for independent use of the stationary walk. In the latter, the short text lost an alternative when a landmark was hidden. This prompted the separate screen check in both field references. The Russian timing reference now also distinguishes leaving the gallery from departing after a break. These last edits were made after the blind comparison. No field access or improvement in writing quality was established.

On controlled cuts for both tasks, the immediate neighbours held no directions. The additional output distinguished a stale direction from the edited one in both packages. A separate local comparison with a direct scan covered 6,138 groups of cuts in 4,362 synthetic layouts per language.

Recheck the [project instructions](../AGENTS.md). Compare outputs on two clean builds. Run the existing CLI without the option to test backwards compatibility.
