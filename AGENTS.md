# Working on Strannik

Read the [development map](docs/development.md) before changing behavior. Start with one reproducible failure. Keep the two packages independent and complete. Edit the owning instruction in both languages and exercise it with a new task. Compare conditions, exceptions and negations. Preserve original evaluation records.

Use synthetic data or material explicitly cleared for publication. Never include a private itinerary, even with names changed. Check map links, metadata and archive contents. Keep research, trials and maintenance code outside the installable folders.

Run the following from the root with Python 3.11+ and an IANA time zone database.

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

Review the staged paths. Report file checks separately from observed agent behavior and from walking the route. Do not claim a tag, release or human review without checking it.
