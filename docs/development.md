# Development and packaging

Keep each behavior in its smallest useful home. The installable root is [skills/strannik](../skills/strannik/). Its [Russian counterpart](../locales/ru/skills/strannik/) keeps the same relative paths. Each core has a 702-word ceiling, measured by whitespace including frontmatter. Review the content first. The ceiling is an upper bound.

| Change | Edit in each language | Retest |
|---|---|---|
| Scope or release decision | SKILL.md and agent metadata if needed | One local scene and one blocked visit |
| Two lines or a skipped stop | references/two-lines.md and scripts/read_guide.py | Compare the last and first instructions around cuts, including both boundaries |
| Motif or point of view | references/stories.md | Enter on day two without context |
| Fact and its validity | references/evidence.md | Regular hours and a dated exception |
| Door, deadline or fallback | references/route.md | Example input, zero margin, unknown and missed entry |
| Inclusion, navigation or media | references/field.md | Alternate door, weak signal and printed exit |
| Handoffs, fixes and metrics | references/review.md | Recheck every affected page and language |
| Time arithmetic | scripts/check_day.py within the package | Update both copies together and run all CLI tests |

The code for each tool is identical in each language so either folder works offline on its own. English diagnostics use stable status strings. Keep the two JSON examples in the route references synchronized. A human must still compare the meaning of translations.

## Release procedure

1. Reproduce the issue with a synthetic case. Capture the old result, apply the narrow correction and use a fresh session to retest. Store observations outside the skill, with limitations.
2. Update VERSION, CHANGELOG.md and both readmes. Keep [the file list](../scripts/manifest.json) exact. Inspect staged source and archive contents for private data, redirects, stale examples and unintended dependencies.
3. Run the commands in [AGENTS.md](../AGENTS.md). Compare generated archives and checksums from two clean builds. The packer only reads the listed files and refuses symlinks. Build output goes to `dist/`.
4. Check the target revision, version and publication scope before publishing. Verify the remote files and any release assets separately. A version in this repository identifies the source. It does not assert an existing release or a completed walk.

## 0.2.0 publication

Read the [release notes](release-v0.2.0.md) and [artwork credits](strannik/README.md). Run the tests and packaging instructions above. For this release the assets are the English and Russian archives, their SHA256SUMS file and the Russian PDF. Use the existing tag and verify the resulting page and asset hashes.

## 0.3.0 publication

Read the [release notes](release-v0.3.0.md). Use a clean build directory. Check `python3 scripts/validate.py --release-tag 0.3.0` against VERSION. The validator also accepts the exact prefixed form `v0.3.0`. Verify both installable ZIPs and SHA256SUMS at the target revision. Keep the historical manifesto available from the source tree.
