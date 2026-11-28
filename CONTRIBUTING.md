# Contributing

The most useful contributions close a gap listed in [`docs/AUDIT.md`](docs/AUDIT.md). The rule is
**evidence first**: a failing test or benchmark case, then the fix.

## Setup

Python 3.9+ only. No dependencies.

```bash
python -m unittest discover -s tests -v
python benchmarks/mutation_test.py        # how many injected defects does the checker catch?
```

For the in-WordPress benchmark (Node 18+) see [`docs/BENCHMARK.md`](docs/BENCHMARK.md#reproduce).

## Where things go

| Change | Edit | Also |
|---|---|---|
| New or better check | `scripts/check_project.py` | a case in `benchmarks/mutation_test.py`, a test |
| Scaffold / template | `assets/templates/*` | lint on PHP 7.4, run it in WordPress if you can |
| Persian wording | `assets/fa-glossary.json` | native-speaker review welcome; say who reviewed |
| Guidance | `references/*.md`, `SKILL.md` | keep SKILL.md short; details belong in references |

## Rules

* Keep the scripts standard-library only and Python 3.9 compatible.
* Never write "verified" about something that was not run. Say what was run and where.
* Add a line to `CHANGELOG.md`. Releases: tag `vX.Y.Z` and the Release workflow publishes the zip.
