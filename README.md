# Strannik

**A place to look. A story to follow. A way back.**

[Русский](README.ru.md) · [Version 0.1.0](VERSION) · [MIT](LICENSE) · [Install](docs/installation.md) · [Try it](examples/tasks.md) · [Evidence](evaluations/README.md)

Strannik is a portable AI skill for writing and checking travel guides. It connects a detail a visitor can notice to a local story, a path between actual entrances and a decision when the day changes. Use it for one paragraph, a self-guided walk, a museum tour, an audio script or an editorial review.

## Try a short walk

Imagine a riverside workshop. The old plan marks a loading bay. The visitor can still see the arch, but the river now runs behind a wall.

> Stand on the square and find the widest arch. Find it on the old plan. Where you might expect a road, the river runs right up to the loading bay. On your way to the bridge, see if you can trace the lost bank.

The scene is fictional. Now give the walk a deadline. At **10:12** you leave the square. It takes 11 minutes to the screening room and 4 minutes to clear security. The film starts at **10:30**. An unknown queue leaves a decision to make.

| Queue | Ready | Decision |
|---|---|---|
| Unknown | Unknown | At most 3 minutes in the queue, assuming all other times hold |
| 2 minutes | 10:29 | 1 minute to spare |
| 3 minutes | 10:30 | No margin |
| 4 minutes | 10:31 | Missed. Keep the riverside story and skip the optional film |

[Run the example](examples/tasks.md). These are input assumptions. Check the real entrances, route, ticket deadline and queue before relying on them.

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

[Use a prompt without installation](docs/portable-prompt.md). The host supplies source access, maps and file tools. The optional [day calculator](skills/strannik/scripts/check_day.py) uses Python 3.11+ and a time zone database. It runs locally on supplied values.

## What's in the skill

| Question | Open when needed |
|---|---|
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
