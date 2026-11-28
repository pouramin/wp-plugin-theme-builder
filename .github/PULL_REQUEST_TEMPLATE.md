## What and why

<!-- One or two sentences. Link the issue or the AUDIT.md item (W1, W3 ...) this addresses. -->

## Evidence

- [ ] `python -m unittest discover -s tests` passes
- [ ] A new or changed behaviour has a test (a regression test that fails before the fix)
- [ ] If it touches the checker: `python benchmarks/mutation_test.py` count noted below
- [ ] If it touches templates: scaffolded output still lints and, ideally, ran in WordPress (`docs/BENCHMARK.md`)
- [ ] `CHANGELOG.md` updated

Mutation test before / after: <!-- e.g. 16/31 -> 20/31 -->
