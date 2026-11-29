# Changelog

All notable changes. Format: [Keep a Changelog](https://keepachangelog.com/). Versions follow SemVer.

## [1.2.0] - 2026-11-29

Optional pairing with the companion skill [`ui-ux-design-engine`](https://github.com/pouramin/ui-ux-design-engine).

### Added
- `scripts/tokens_to_theme_json.py`: applies a design-token set (`tokens.flat.json` from that skill's
  `generate_tokens.py`) to a block theme: `theme.json` palette (keeps the scaffold's `base`, `contrast`,
  `primary`, `secondary` slugs), font sizes, spacing sizes (slugs 30-60 equal the scaffold's values), link and
  button styles, and a `styles/dark.json` variation. Refuses to write when any text pair is under 4.5:1; keeps font
  families, layout, template parts and line height; idempotent; `--dry-run`.
- `references/design-hand-off.md` and a short "Design work (optional companion)" paragraph in `SKILL.md`: when to hand
  off, how to check the skill is installed, who decides what, the flow, and what is not mapped. Nothing changes
  when the companion is not installed.
- `assets/fa-glossary.json`: Persian for the 19 names the bridge creates (not reviewed by a native speaker).
- `examples/theme-persian-cafe/after-design-engine/`: the café theme restyled from generated tokens, with its zip.
- 18 tests for the bridge (`tests/test_tokens_bridge.py`, trimmed fixture of the real generator output).
- `benchmarks/runtime/probe_theme_B.php`: extra checks that run only for themes with a `styles/` folder (dark
  variation registered and translated, preset CSS variables, translated size and colour names). The earlier A/B
  results are unaffected (re-run: still 21/21).

### Verified
Real WordPress 7.1.5 / PHP 7.4, `WP_DEBUG` on: the restyled theme passes 28/28 probe checks and 20/20 strings in
Persian (`benchmarks/results/runtime_B_after_design_engine.json`); independent rubric 29/29.

### Not verified
Running the companion skill's rendered checks (responsive, axe, RTL) against a WordPress-served page.

## [1.1.0] - 2026-11-28

First public package: the skill as audited, four bugs fixed, tests, benchmarks, and worked examples.
Every fix below was found by a failing run, and each has a regression test in `tests/test_scripts.py`
(the three script/doc fixes fail against the 1.0.0 files and pass now).

### Fixed
- **Jalali dates fatal on a default WordPress site.** The recipe in `references/i18n-persian-rtl.md`
  passed `wp_timezone_string()` straight to `IntlDateFormatter`. On any site that never picked a city that
  returns `+00:00`, and ICU throws `IntlException: No such time zone`. Found by running a plugin built from
  the recipe in WordPress 7.1.5 / PHP 7.4 (`benchmarks/results/runtime_A_after_round1.json`); the doc had
  marked the snippet "verified" for IANA zones only. The recipe now maps offsets to `GMT+hh:mm`, catches
  `Throwable` and falls back to Gregorian.
- **`scaffold.py block-theme` never bundled the Persian font on Windows** (two stacked bugs, both silent
  except for a one-line note): `subprocess.run(["npm", ...])` cannot start `npm.cmd` (`WinError 2`); after
  that, `tar -xzf ... "Vazirmatn[wght].woff2"` treats `[wght]` as a glob and exits 1. The fetch now uses the
  path `shutil.which` resolved and extracts with Python's `tarfile`.
- **`check_project.py` false positive on RTL-safe CSS.** `margin: 0 0 .5rem` (3 values) was reported as
  "physical left/right"; shorthands with 1-3 values, or 4 values whose 2nd equals the 4th, are
  horizontally symmetric. Only genuinely asymmetric shorthands are flagged now.

### Added
- `references/qa-and-delivery.md`: a verified recipe for running a plugin/theme in real WordPress with only
  Node installed (WordPress Playground), including the pitfalls hit (`--php` ignored without a blueprint
  pin, Git Bash path rewriting, forcing `fa_IR`).
- `tests/` - 10 self-tests (scaffold -> i18n -> check -> package, `.mo` plural/context/CRLF round trip,
  regression tests for the fixes above).
- `benchmarks/` - the before/after benchmark: scenario prompts, an independent rubric (25 checks for plugins, 29 for themes), a
  runtime probe that runs inside real WordPress, a PHP-in-WASM linter, a 31-defect mutation test, results.
- `examples/` - two before/after project pairs (plugin, block theme) with installable zips.
- `docs/AUDIT.md`, `docs/BENCHMARK.md`, `README.md`, `LICENSE` (GPL-2.0-or-later), CI workflow,
  `tools/build_release.py`.

### Known and not changed (see `docs/AUDIT.md`)
The checker misses 15 of 31 injected defect classes; only 3 of the 6 advertised deliverable types have a
scaffold; English-only projects cannot be packaged without `--skip-check`; `build/` is invisible to string
extraction; no validation of reserved-word namespaces.

## [1.0.0]

The skill as received: `SKILL.md`, 10 references, 4 scripts, 3 scaffolds, `fa-glossary.json`.
