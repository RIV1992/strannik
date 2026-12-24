# Strannik

[Русский](README.ru.md) · [Manifesto](MANIFESTO.md) · [Version 0.3.0](VERSION) · [Changes](skills/strannik/CHANGELOG.md) · [MIT](LICENSE) · [Install](docs/installation.md) · [Try it](examples/tasks.md) · [Evidence](evaluations/README.md)

**[0.3.0 · After the cut](docs/release-v0.3.0.md)** · A stop disappeared from the walk. Does the narration still send visitors there? Check the surviving directions on both sides.

<picture>
  <source media="(max-width: 680px)" srcset="docs/strannik/en/cover-mobile.png">
  <img alt="Strannik. A pine divides Cézanne’s landscape. The mountain is on the left. To the right of the trunk, pale arches cross the valley." src="docs/strannik/en/cover.png">
</picture>

**The green line gets you there.**<br>
**The terracotta line gives you a reason to go.**

**Strannik** is a skill for writing guidebooks, travel essays and audio guides. It helps you decide where to linger and whether you have enough time to get back.

## Forty minutes in Aix

> $strannik, we’re at the fountain. It’s 15:20 and we have to be back by four. Can we walk to the garden and spend a little time with the Cézanne in our book?

For this example, allow 12 minutes each way, at least five minutes with the painting and a five-minute buffer. The painting is real. The meeting point and walking times are illustrative.

**Yes, if you leave now.** You’ll reach the garden at 15:32. That gives you 11 minutes with the painting. Leave the garden at 15:43 and you’ll be back at the fountain at 15:55.

You can open the book right here. The pine on the cover catches your eye first. Just to the right of its trunk, a row of pale arches runs across the valley. What travels over them?

<details>
<summary><strong>Look closer at the arches</strong></summary>

The arches look so much like a Roman aqueduct that you can almost picture the water flowing along it. But once you know it’s a railway viaduct, you keep expecting a train to emerge from behind the pine.

[The Met’s catalogue entry](https://www.metmuseum.org/art/collection/search/435877) identifies the viaduct and notes the resemblance to an aqueduct. The imagined train belongs to the storyteller.

</details>

<details>
<summary><strong>What if we leave ten minutes later?</strong></summary>

**Stay at the fountain.** At 15:30 you have half an hour left. Allow 24 minutes for walking and keep five in reserve. That leaves a single minute with the painting. Here at the fountain, you have time for the whole spread.

<picture>
  <source media="(max-width: 680px)" srcset="docs/strannik/en/timing-mobile.png">
  <img alt="A 15:20 start gives you 11 minutes in the garden. A 15:30 start leaves one. Both options require leaving at 15:43, returning at 15:55 and meeting at 16:00." src="docs/strannik/en/timing.png">
</picture>

</details>

## How Strannik works

<picture>
  <source media="(max-width: 680px)" srcset="docs/strannik/en/process-mobile.png">
  <img alt="Two tasks come together in one guide. Check the walk and the 15:43 departure. Verify the arches against the museum record, then give readers time to look before explaining." src="docs/strannik/en/process.png">
</picture>

**You can join the walk halfway through.** Even if you skipped the story, you should be able to open the guide in the garden and find out when to leave and where to go.

**You can read the story at home.** Even if you skip the garden, the painting is there to explore. The caption gives the artist and the date. You choose when to open the explanation.

<details>
<summary><strong>Run the example</strong></summary>

Run from the repository root with Python 3.11+ and IANA time zone data.

```bash
python3 skills/strannik/scripts/check_day.py examples/strannik/1520.json
python3 skills/strannik/scripts/check_day.py examples/strannik/1530.json
```

The first plan gives you 11 minutes in the garden and returns `FITS`. The second tests a minimum five-minute visit. It returns `MISSED` on the way back because it falls four minutes short of the required buffer. The second command intentionally exits with code 1.

```bash
python3 skills/strannik/scripts/read_guide.py route examples/strannik/guide.en.json --start garden
python3 skills/strannik/scripts/read_guide.py story examples/strannik/guide.en.json
python3 skills/strannik/scripts/read_guide.py preview examples/strannik/guide.en.json
```

The first command isolates directions starting at the garden. The second extracts the story. The third collects place names, titles, captions and image descriptions so an editor can spot early giveaways.

Cut the garden and inspect the instruction left at the fountain.

```bash
python3 skills/strannik/scripts/read_guide.py route examples/strannik/guide.en.json --skip garden --joins
```

The remaining instruction still promises arrival at the garden at 15:32. The editor sees where to intervene. For the late start, try “Stay at the fountain. Open the book here.”

In the [mill example](examples/after-edit.md), the section before the removed footbridge contains only a story. Add `--nearest` to see the last surviving direction before that story.

```bash
python3 skills/strannik/scripts/read_guide.py route examples/shorten.json --skip cross --skip shed --joins --nearest
```

In `before`, the section `look` has no direction. The `nearest_before` field points to the north exit at `fork`. No directions remain after the cut.

The scripts use the data you supply. Actual walking conditions, hours and access still need checking.

</details>

## Choose a package

| Instructions | Copy the entire folder |
|---|---|
| English | [skills/strannik](skills/strannik/) |
| Русский | [locales/ru/skills/strannik](locales/ru/skills/strannik/) |

Install one language per agent directory. Both use the same skill name. The guest can receive the guide in another language.

```text
Use $strannik to turn my notes into a two-hour walk.
Keep the reserved visit, leave time to rest and show where to cut the walk
if it rains. Give me the guest text first, then any checks still needed.
```

[Use a prompt without installation](docs/portable-prompt.md). The host supplies source access, maps and file tools. The optional [day calculator](skills/strannik/scripts/check_day.py) uses Python 3.11+ and a time zone database. It runs locally on supplied values. For incomplete inputs, [request bounds](skills/strannik/references/route.md#what-a-gap-still-tells-you) with `--bounds`.

## What's in the skill

| Question | Open when needed |
|---|---|
| Where do the route and the essay meet? | [Two lines](skills/strannik/references/two-lines.md) |
| What might a guest notice for the first time? | [Stories](skills/strannik/references/stories.md) |
| What does the source establish and when could that change? | [Evidence](skills/strannik/references/evidence.md) |
| Can the group make the next entrance in time? | [Route](skills/strannik/references/route.md) |
| Can someone follow this in print, on a phone, by ear or with a guide? | [Field work](skills/strannik/references/field.md) |
| What has been checked and what still calls for a visit? | [Review](skills/strannik/references/review.md) |

Keep the guest copy clean. An editor can request a scoped decision. **DRAFT** records missing scope or dates, **BLOCK** identifies a critical obstacle and **REVIEW** passes desk-checked material to a human. Arithmetic alone cannot certify a route.

## Maintain

See [AGENTS.md](AGENTS.md), [development](docs/development.md), [research](research/README.md), [checks and limits](evaluations/README.md) and [changes](CHANGELOG.md). Examples are synthetic. Publish no personal routes, addresses, tickets or private screenshots.

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

---

Cover artwork by Paul Cézanne, [Mont Sainte-Victoire and the Viaduct of the Arc River Valley](https://www.metmuseum.org/art/collection/search/435877), 1882–85. The Metropolitan Museum of Art, 29.100.64. Public Domain.
