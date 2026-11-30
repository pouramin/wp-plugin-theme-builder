# benchmarks

Everything needed to measure the skill rather than argue about it. Method, caveats and results:
[`../docs/BENCHMARK.md`](../docs/BENCHMARK.md). Findings: [`../docs/AUDIT.md`](../docs/AUDIT.md).

| File | Purpose | Needs |
|---|---|---|
| `scenarios/A-*.md`, `B-*.md` | The prompts and the identifier contract both builds were given | - |
| `mutation_test.py` | Inject 31 known defects one at a time; report which the skill's checker and the independent grader catch | Python |
| `grade.py` | Independent static rubric (25 plugin / 29 theme checks). Shares no code with `scripts/check_project.py` | Python |
| `runtime_test.py` + `runtime/probe_*.php` | Run a plugin or theme inside real WordPress (Playground, PHP 7.4, `WP_DEBUG`), exercise it, read `debug.log` | Node 18+, `@wp-playground/cli` |
| `runtime_test.py --kind classic` + `runtime/probe_theme_classic.php` | Run a classic theme (or a child, with `--parent-dir`) in real WordPress, optionally with `--with-plugin elementor`; one request per template view | Node 18+, `@wp-playground/cli` |
| `tools/php_lint.mjs` | Syntax check with PHP 7.4 / 8.3 compiled to WASM (no native PHP) | Node, `@php-wasm/node`, `@php-wasm/universal` |
| `report.py` | Rebuild `results/SUMMARY.md` from the JSON results | Python |
| `results/` | The committed outputs of the runs described in `docs/BENCHMARK.md` | - |

`results/runtime_*_round1.json` are the runs **before** the Jalali timezone fix and are kept deliberately.

Install the Node tools once, outside the repository if you like:

```bash
npm i @wp-playground/cli @php-wasm/node @php-wasm/universal
export NODE_PATH="$PWD/node_modules"            # so php_lint.mjs finds @php-wasm
export MSYS_NO_PATHCONV=1                        # Git Bash on Windows only
```
