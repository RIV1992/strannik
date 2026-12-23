# Changelog

## 0.3.0 · After the cut / После сокращения · 2026-12-23

- Add optional `--nearest` to `read_guide.py route --skip ID --joins`. Inspect the closest surviving directions across story-only sections. Existing output stays unchanged when the flag is absent.
- Ship offline [English](skills/strannik/CHANGELOG.md) and [Russian](locales/ru/skills/strannik/CHANGELOG.md) changelogs, linked directly from both instructions.
- Check the short screen text on its own when a landmark is hidden.
- Align fixed-start guidance across languages and distinguish missing the start from late admission. The day calculator is unchanged.
- Add [practice cases](examples/after-edit.md), [regression checks](tests/test_after_edit.py) and [bilingual notes](docs/release-v0.3.0.md). Accept matching release tags with or without a leading v.

## 0.2.0 · Two Lines / Две линии · 2026-12-23

- Introduce the [manifesto](MANIFESTO.md), [русский текст](MANIFESTO.ru.md) and an illustrated Russian print edition.
- Pair a solid route with a short dashed cue to an observation. Keep directions intelligible in monochrome and when the story is closed.
- Add a local reading tool with route, story and preview views, start and skip controls, and an opt-in `--joins` review of directions on both sides of each cut. No automatic rerouting.
- Add the bilingual Aix exercise, narrow and wide README artwork, tests for the two departure times and the contents of both packages. Preserve the existing day calculator interface.
- Require matching script contents and version markers in both packages.

## 0.1.0 · 2026-12-22

- Distribute the source and both installable folders under the [MIT license](LICENSE).
- Introduce standalone English and Russian packages for place-based storytelling and itinerary review.
- Route to five references for stories, evidence, timing, field practice and editorial review.
- Separate a guest's copy from a scoped editorial decision. Bring access constraints forward before the affected leg.
- Include a local day calculator, synthetic timing cases, language checks and repeatable packaging.
