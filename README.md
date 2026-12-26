<picture>
  <source media="(max-width: 680px)" srcset="docs/strannik/en/cover-mobile.png">
  <img src="docs/strannik/en/cover.png" width="1800" alt="In Cézanne’s painting, a pine frames the mountain on the left and a row of pale arches on the right.">
</picture>

I use **Strannik** to write walking guides, travel essays and audio tours. The hardest part is knowing when to stop talking.

[Install](docs/installation.md) · [Try a walk](examples/tasks.md) · [Russian version](README.ru.md) · [Version 0.3.0](docs/release-v0.3.0.md)

**3:30 pm, by the fountain in Aix.** We’ve decided to skip the garden. In my headphones, the guide still says we’ll be there in two minutes.

<details>
<summary>What would you cut from the recording?</summary>

I’d cut the directions to the garden. And a little further on, I’d cut the directions back. We’re still at the fountain.

I’d keep the bit about Cézanne. We’ve got the book with us.

</details>

## Ten minutes earlier

> It’s 3:20 pm. We’re by the fountain and we have to be back here at four. Can we walk to the garden and spend a little time with the Cézanne in our book?

In this [fictional walk in Aix](examples/strannik/guide.en.json), the garden is twelve minutes away. I’d like at least five minutes with the painting and five to spare before the meeting.

**If we go now, we have eleven minutes in the garden.** We’ll get there at 3:32. At 3:43 we’ll need to get up from the bench to be back at the fountain by 3:55.

<details>
<summary><strong>Why stay at the fountain at 3:30?</strong></summary>

We have half an hour left. Take out 24 minutes for the walk and the five we want to keep in reserve. That leaves one minute on the bench. I’d rather open the book here.

<picture>
  <source media="(max-width: 680px)" srcset="docs/strannik/en/timing-mobile.png">
  <img alt="A 15:20 start gives you 11 minutes in the garden. A 15:30 start leaves one. Both options require leaving at 15:43, returning at 15:55 and meeting at 16:00." src="docs/strannik/en/timing.png">
</picture>

</details>

## A detail in the painting

Look just to the right of the pine. A row of pale arches crosses the valley. What travels over them?

<details>
<summary><strong>Look closer</strong></summary>

It looks like a Roman aqueduct. But it’s a railway viaduct, and now I find myself waiting for a train to come out from behind the pine.

[The Met’s catalogue entry](https://www.metmuseum.org/art/collection/search/435877) identifies the viaduct and mentions the resemblance to an aqueduct.

</details>

## Reading the guide two ways

Follow the green line if you’ve just arrived in the garden. You can find the way back and the time to leave without listening to the whole story.

The terracotta line is for the story. You can follow it at home with the book open. I’d give you a moment to look at the arches before telling you what they carry.

<picture>
  <source media="(max-width: 680px)" srcset="docs/strannik/en/process-mobile.png">
  <img alt="Two tasks come together in one guide. Check the walk and the 15:43 departure. Verify the arches against the museum record, then give readers time to look before explaining." src="docs/strannik/en/process.png">
</picture>

<details>
<summary><strong>Check the timing and edit the route</strong></summary>

Run these commands from the repository root with Python 3.11 or later and IANA time zone data.

```bash
python3 skills/strannik/scripts/check_day.py examples/strannik/1520.json
python3 skills/strannik/scripts/check_day.py examples/strannik/1530.json
```

The 3:20 plan returns `FITS`. Starting at 3:30 and spending five minutes in the garden gets us back at 3:59, four minutes later than our target. Expect `MISSED` and exit code 1 for the second command.

```bash
python3 skills/strannik/scripts/read_guide.py route examples/strannik/guide.en.json --start garden
python3 skills/strannik/scripts/read_guide.py story examples/strannik/guide.en.json
python3 skills/strannik/scripts/read_guide.py preview examples/strannik/guide.en.json
```

Read the directions from the garden, then the story alone. The third command lets you check whether a place name, title, caption or image description gives away the answer about the arches too soon.

[Version 0.3.0](VERSION) adds a way to check directions [after a cut](docs/release-v0.3.0.md). Cut the garden and inspect the instruction left at the fountain.

```bash
python3 skills/strannik/scripts/read_guide.py route examples/strannik/guide.en.json --skip garden --joins
```

Look for the line promising you’ll reach the garden at 15:32. Now that you’ve cut the garden, it needs to go too.

In the [mill example](examples/after-edit.md), the section before the removed footbridge contains only a story. Add `--nearest` to see the last surviving direction before that story.

```bash
python3 skills/strannik/scripts/read_guide.py route examples/shorten.json --skip cross --skip shed --joins --nearest
```

In `before`, the section `look` has no direction. The `nearest_before` field points to the north exit at `fork`. No directions remain after the cut.

The scripts use your times. Check the paths, opening hours and access before taking anyone on the walk.

</details>

## Choose the language of the instructions

| Instructions | Copy the entire folder |
|---|---|
| English | [skills/strannik](skills/strannik/) |
| Russian | [locales/ru/skills/strannik](locales/ru/skills/strannik/) |

Install one folder per assistant. Both use the name `strannik`. You can ask for the guide in a different language.

```text
Use $strannik to turn my notes into a two-hour walk.
Keep the reserved visit, leave time to rest and show where to cut the walk
if it rains. Give me the guest text first, then any checks still needed.
```

For a single walk, paste the [short brief](docs/portable-prompt.md) into a chat. Your assistant needs its own access to sources, maps and files. The optional [day calculator](skills/strannik/scripts/check_day.py) runs locally with Python 3.11 or later and a time zone database.

## Inside Strannik

| Question | Guide |
|---|---|
| Where do the route and the essay meet? | [Two lines](skills/strannik/references/two-lines.md) |
| What might a guest notice for the first time? | [Stories](skills/strannik/references/stories.md) |
| What does the source establish and when could that change? | [Evidence](skills/strannik/references/evidence.md) |
| Will the group arrive in time for the next booking? | [Route](skills/strannik/references/route.md) |
| Can someone follow this in print, on a phone, by ear or with a guide? | [Field work](skills/strannik/references/field.md) |
| What has been checked and what still calls for a visit? | [Review](skills/strannik/references/review.md) |

Keep editorial notes separate from the text guests will hear. If you ask for a decision, **DRAFT** means dates or scope are missing. **BLOCK** flags a critical obstacle. **REVIEW** means the desk checks are complete and a person still needs to review the walk.

## Working on Strannik

[Manifesto](MANIFESTO.md) · [Sample requests](examples/tasks.md) · [Skill changes](skills/strannik/CHANGELOG.md) · [MIT](LICENSE)

[Maintainer notes](AGENTS.md) · [Development](docs/development.md) · [Research](research/README.md) · [Test results](evaluations/README.md) · [Changelog](CHANGELOG.md)

Use fictional examples. Keep personal routes, addresses, tickets and private screenshots out of public contributions.

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

---

Cover artwork by Paul Cézanne, [Mont Sainte-Victoire and the Viaduct of the Arc River Valley](https://www.metmuseum.org/art/collection/search/435877), 1882–85. The Metropolitan Museum of Art, 29.100.64. Public Domain.
