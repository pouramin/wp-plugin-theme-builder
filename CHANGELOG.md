# Changelog

All notable changes. Format: [Keep a Changelog](https://keepachangelog.com/). Versions follow SemVer.

## [1.4.0] - 2026-11-30

Scroll and loading effects, learned from marketplace demos and built without their problems. See `docs/MOTION-STUDY.md`.

### Added
- **`scaffold.py classic-theme|block-theme --motion`**: copies `assets/motion/{motion.css,motion.js}` and `inc/motion.php`
  into the theme and loads it from `functions.php`. Effects are CSS classes, so a client can use them from Elementor's
  CSS Classes field or the block editor's Additional CSS class(es): scroll reveal (fade, rise, slide from the inline
  start/end, zoom, stagger), image wipe (`clip-path`), text reveal by word, line or (Latin only) letter, counters,
  marquee, parallax, magnetic button, typed text. Options through one filter (`<prefix>_motion`): custom cursor,
  preloader, native smooth anchors, all off by default. About 6 KB CSS and 12 KB JS unminified, no library, no jQuery,
  loaded in the footer with `defer`.
- **Safety rules built in**: content stays visible without JavaScript (hidden states only under `html.has-motion`, a CSS
  fail-safe at 2.5 s if the script never starts); `prefers-reduced-motion` turns everything off in three layers; no
  motion in the Customizer preview or Elementor's editor/preview; Persian text is never split into letters
  (`.mo-chars` falls back to words); every horizontal offset multiplies by `--mo-dir` so slides, wipes and marquees
  mirror in RTL; counters and typed text follow the element's `lang` (Persian digits on a Persian block); the
  preloader never waits for `window.load` and lifts itself by 1.5 s with CSS alone.
- `references/motion-effects.md`, `assets/motion/demo.html` (every effect, English and Persian), `docs/MOTION-STUDY.md`,
  `benchmarks/market/effects.js` + `effects_summary.json` (anonymised: three Envato Elements demos),
  `benchmarks/motion/browser_checks.js` (23 browser checks) and `benchmarks/results/motion_browser.json`.
- 10 tests (`tests/test_themes.py::MotionModule`); CI lints the generated `inc/motion.php` and runs `node --check` on `motion.js`.
- SKILL.md: a motion row in Step 1 and Step 2, the `--motion` flag in Step 3.

### Verified
Real WordPress 7.1.5 / PHP 7.4 in a visible browser pane: `browser_checks.js` **23/23 on a classic theme and 23/23 on a
block theme**; the preloader's timeline (gone by about 1.1 s; by 2 s with `motion.js` blocked), the cursor ring and
smooth anchors were watched separately. Both scaffolds pass `check_project.py` with 0 errors and 0 warnings; PHP 7.4 and
8.3 parse all 15 files; 55 tests pass.
Two bugs were found by running it and fixed: counters used the page language instead of the element's, and the harness
mis-measured under smooth scrolling.

### Not verified
How the effects look (timing, easing and distances are defaults, not designed); a real OS-level reduced-motion setting
(emulated); touch devices; Safari and Firefox; Elementor's editor and Elementor Pro; performance on long pages. Not
built: pinned/scrubbed timelines, horizontal scroll-jacking, inertial smooth scrolling, page transitions, WebGL (reasons
in `references/motion-effects.md`). GSAP is not bundled (proprietary no-charge license, not GPL).

## [1.3.0] - 2026-11-30

Two proposals from `docs/MARKET-STUDY.md`: Elementor-ready classic and child themes, and Persian digits by font.

### Added
- **`scaffold.py classic-theme`**: a PHP-template theme that works with Elementor and without it. Templates for header,
  footer, index, single, page, archive, search, 404, comments and sidebar; `inc/elementor.php` registers Elementor's
  Theme Builder locations (Pro) and every template falls back to its own markup; logical CSS only, skip link,
  `wp_body_open()`, one `<h1>` per view, bundled Vazirmatn, Persian translation seeded for every string.
- **`scaffold.py child-theme --parent <folder>`**: `Template:` header, the child's own text domain, and a stylesheet
  enqueue that puts the parent first.
- **`--digits fa` (block and classic themes)**: bundles Vazirmatn's official Farsi-Digits build (`--fd-weights`,
  default 400,500,700, about 48 KB each) next to the variable font and applies it only on Persian pages
  (`html:lang(fa)`), with `.digits-latin` for numbers that must stay Latin. Verified by rendering: it also turns
  "Order 4815" into "Order ۴۸۱۵" inside English text, which is why it is scoped.
- **Checker**: classic themes are scanned for visible text typed into PHP templates; child themes (a `Template:` header)
  no longer need `index.php`.
- **`i18n_tool.py`**: the glossary can seed plural entries with a JSON list `[form for 1, form for other]`. Without it a
  fresh scaffold with a plural string failed its own checker.
- **SKILL.md**: "Theme architecture" decision (ask once: Elementor-based classic theme or block theme; unattended default
  by what the request mentions), the new scaffold commands, `references/classic-and-child-themes.md` rewritten,
  `i18n-persian-rtl.md` section 6 on Persian digits by font, pointers in the block-theme and Elementor references.
- `assets/fa-glossary.json`: Persian for the classic-theme strings and the "Vazirmatn FD" family (unreviewed by a native speaker).
- `benchmarks/runtime/probe_theme_classic.php` and `runtime_test.py --kind classic [--parent-dir] [--with-plugin elementor]`:
  renders every template type in real WordPress with Elementor installed from wordpress.org.
- `examples/theme-classic-elementor/`: a classic theme (Persian digits) and its child, with zips.
- 17 tests (`tests/test_themes.py`).

### Fixed
- **Parent themes enqueued `get_stylesheet_uri()`**, which is the *child's* `style.css` when a child is active, so the
  child's CSS loaded before the parent's. Found by the classic-theme runtime test (its first run reported the parent's
  link after the child's; that run's output was overwritten by the fixed re-run and is not kept, but the check that
  caught it, `parent_style_loaded_before_child_style`, is in the probe). Parents now enqueue `get_template_directory_uri() . '/style.css'`. This also applies to the
  existing `block-theme` scaffold, where a child would otherwise have lost the parent's `style.css` (for example the
  Persian-digits rule).

### Verified
Real WordPress 7.1.5 / PHP 7.4.33, `WP_DEBUG` on, Elementor installed from wordpress.org: classic theme **52/52**, its child
**53/53**, classic theme with no builder **48/48** (`benchmarks/results/runtime_C_*.json`).

### Not verified
Elementor Pro's Theme Builder locations (Pro is not installable here, so only the fallback path runs); how the themes look
in a browser; the Persian wording of the new strings.

`--digits fa`: the Farsi-Digits font itself was verified by rendering it in isolation (Latin 0-9 come out as Persian
digits, also inside English text). Inside WordPress only the **wiring** is checked: the faces the stylesheet references
exist on disk and the rule is scoped to `html:lang(fa)`. No run confirmed the digits appear on a rendered Persian page, and
fonts chosen in Elementor's own Site Settings override the theme stack (documented in `classic-and-child-themes.md`).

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
