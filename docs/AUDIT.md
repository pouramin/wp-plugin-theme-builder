# Audit of the `wp-plugin-theme-builder` skill

Audited 2026-11-28 against the files as received (version 1.0.0 in `CHANGELOG.md`). Everything below is
backed by something you can re-run; where a claim comes from reading code only, it says so.

## Verdict

A **good skill for one thing and a thin one for the rest.** For *WordPress plugins and block themes that must
ship in Persian and English*, it measurably delivers what a bare prompt does not: a compiled `.mo`, a `.pot`
with the right contexts, an installable zip, a bundled licensed Persian font, and string coverage that is
100 % at runtime. It does **not** make the PHP itself safer or better than a careful baseline (both builds
passed every security probe), and its own checker is blind to about half of the defect classes its rules
warn about. Of seven deliverable types, five now have working scaffolds (as received: three of six; 1.3.0 added
the classic and child themes).

| Area | Rating | One-line reason |
|---|---|---|
| Plugin scaffold + Persian i18n pipeline | Strong | 39/39 runtime checks, 29/29 strings translated in real WordPress |
| Block-theme scaffold | Strong (Windows font fetch was broken, now fixed) | 21/21 runtime checks; all 6 templates + patterns render |
| Elementor addon scaffold | Unproven | Lints on PHP 7.4 and passes the static checker; **never run with Elementor installed** |
| Classic and child themes (Elementor-ready) | Good (added in 1.3.0) | Run in WordPress with Elementor installed: 52/52 and 53/53; the Theme Builder (Pro) location path is untested |
| Motion module (`--motion`, added in 1.4.0) | Good for what it covers; looks unreviewed | 23/23 browser checks on a classic and a block theme (reveals, Persian-safe text splitting, RTL direction, fail-safes, reduced motion); nobody has judged how it looks, and pinned/scrubbed/inertial scrolling is deliberately not built |
| Gutenberg blocks, Elementor import JSON/kits | Docs only | No scaffold, no templates, no checks |
| Static checker (`check_project.py`) | Fair | Caught 16 of 31 injected defects |
| Verification story | Good intent, no tooling | Tells you to run WordPress; ships nothing to do it (added here) |

## Method and limits

* **Read** every file (SKILL.md, 10 references, 4 scripts, 3 template sets, glossary).
* **Ran** the workflow end to end on Windows 11 / Python 3.11 / Node 26: scaffold all three types, check,
  translate, package.
* **Mutation test** (`benchmarks/mutation_test.py`): one known defect injected at a time into a clean
  scaffold, 31 defects, mapped to the rules in SKILL.md Step 4.
* **Edge probes** on the scripts (English-only project, reserved-word namespace, strings under `build/`,
  `.mo` plural/context/CRLF round trip).
* **Real WordPress**: WordPress 7.1.5 on PHP 7.4.33 through WordPress Playground (CLI 3.1.66, `WP_DEBUG` on,
  Intl enabled), two projects x two builds. See `docs/BENCHMARK.md`.
* **Not tested**: how RTL actually *looks* in a browser; the Elementor editor; the block editor (block
  validation / "Attempt recovery"); WooCommerce; multisite; anything on MySQL (Playground uses SQLite);
  PHP 8.x runtime behaviour beyond a syntax check; whether the *description* triggers the skill in a live
  agent. The Persian wording was not reviewed by a native speaker.

---

## Strengths

**S1. The scaffolds work the first time.** Plugin, block theme and Elementor addon all parse on PHP 7.4
(the declared minimum). The plugin and theme activate in real WordPress with no PHP notice or warning attributed to them in
`debug.log` (the theme run's log is empty; the plugin run's has one core warning from `wp-admin/includes/plugin.php`,
provoked by the probe's synthetic admin-menu call); the plugin's shortcode renders; the theme's six templates render and every `wp:pattern` reference resolves.
*(benchmarks/results/runtime_A_after.json, runtime_B_after.json, lint_*.jsonl)*

**S2. The dependency-free `.po` -> `.mo` compiler is correct.** Plural forms, `msgctxt`, escaped quotes,
multi-line headers and CRLF files (what Poedit writes on Windows) all round-trip through Python's stdlib
`gettext`. In WordPress, 29/29 plugin strings and 20/20 theme strings come out in Persian. A baseline without
a compiler got 0/17 and 0/20. *(tests/test_scripts.py::I18n, runtime results)*

**S3. String extraction goes beyond `__()`.** It also pulls `theme.json` names with WordPress's own contexts
("Color name", ...), pattern header `Title`/`Description`, `block.json` titles/keywords and plugin/theme
headers. Proof at runtime: in `fa_IR` the pattern titles and palette names are Persian (after) versus English
(before). Most hand-built themes miss this entirely.

**S4. Persian-specific knowledge is concentrated and correct.** Digit conversion *before* `absint()` (a
shortcode `count="۱"` works; a rating typed as `۴` is saved as 4), Jalali via `intl`, ZWNJ/half-space and
Persian `ی`/`ک` rules (the rubric's orthography check passes), Vazirmatn bundling with its OFL licence,
`letter-spacing` and italics warnings, a WordPress-admin glossary.

**S5. Packaging is right and guarded.** `slug/` at the zip root, dev files excluded, and the packager
refuses to build while the checker reports errors (tested).

**S6. Honest reporting is a rule, not an afterthought.** SKILL.md Step 6-7 and `qa-and-delivery.md` tell the
agent to say "statically checked; not run inside WordPress" rather than imply testing. This audit used that
principle on itself.

**S7. Lean and portable.** SKILL.md is 103 lines / ~1,350 words with progressive disclosure into references;
the description is 805 characters (under the 1,024 limit); scripts need only Python 3. Works as a plain
instruction file in other agents (`using-in-other-agents.md`).

**S8. Sensible boundaries.** No invented gateway APIs, no nulled code, no telemetry, no hand-editing a live
site, explicit "leave a marked stub" rule.

### What it does *not* improve (important)

In both scenarios the hand-written baseline matched the skill's build on nonce + capability checks, output
escaping, REST `permission_callback`, SQL, uninstall cleanup, digit conversion and Jalali logic. The skill's
measurable edge is **tooling and packaging, not code quality**. Treat claims that "the rules make the code
safer" with caution: the rules are good, but a careful model already follows most of them.

---

## Weaknesses

Severity: **High** = breaks a user's result; **Med** = silently weakens a guarantee the skill advertises;
**Low** = friction. Status: *Fixed* here / *Open*.

| # | Sev | Weakness | Evidence | Status |
|---|---|---|---|---|
| W1 | High | **Jalali recipe fatals on a default WordPress site.** `wp_timezone_string()` returns `+00:00` when no city is set; `IntlDateFormatter` throws. The doc called it "verified". A plugin built from it crashed the page. The independent baseline made the same mistake. | `runtime_A_*_round1.json`: `jalali_no_crash_default_timezone` fails for both | **Fixed** (recipe + test) |
| W2 | High (Windows) | **Persian font never bundled on Windows**, two stacked bugs: `npm` is `npm.cmd` (`WinError 2`), then `tar` globs `[wght]` (exit 1). The scaffold prints one line and carries on, so the theme silently ships without its font. | reproduced on this machine; `tests/...font_fetch...` fails on 1.0.0 | **Fixed** |
| W3 | Med | **The checker misses 15 of 31 defect classes**, including ones SKILL.md calls decisive: `echo get_option()` (unescaped call result), `printf('<a href="%s">', $url)`, input only `wp_unslash()`-ed, an `admin_post_` handler with no nonce and no capability check, SQL built on a previous line, public write route, `unserialize()`, `file_get_contents($url)`, `include` of a user path, concatenated translations, `letter-spacing`, `translateX`/`background-position`, incomplete `uninstall.php`, PHP-8-only syntax in a PHP 7.4 plugin, leftover `var_dump`. Rule 4 ("nonce **and** capability") is only checked for `wp_ajax_*`. | `benchmarks/results/mutation.md` | Open |
| W4 | Med | **No runtime test ships.** The skill tells you to run WordPress but gives no script; static checks cannot see W1. | W1 was invisible to `check_project.py` | **Partly fixed**: recipe added to `qa-and-delivery.md`; runner lives in `benchmarks/` |
| W5 | Med | **Three of six advertised deliverables had no scaffold**: Gutenberg blocks, classic/child themes, Elementor import JSON/kits were prose only. | `assets/templates/` had plugin, elementor-addon, block-theme | **Partly fixed in 1.3.0**: classic-theme and child-theme scaffolds. Gutenberg blocks and Elementor kits still open |
| W6 | Med | **Persian is mandatory.** `scaffold --no-i18n` then `package_zip` refuses (3 errors: no `.pot`, `.po`, `.mo`); the only way out is `--skip-check`, which also skips every real check. `check_project` hard-codes `fa_IR`. Other languages are second-class. | edge probe P1 | Open |
| W7 | Low-Med | **`build/`, `bin/`, `tests/` are invisible to string extraction and the checker.** Compiled Gutenberg blocks (`build/render.php`) lose their strings. | probe P3: string in `build/render.php` -> 0 hits in `.pot` | Open |
| W8 | Low | **Reserved-word namespace.** `--prefix print` generates `namespace Print;`, a parse error on PHP 7.4 (parses on 8.x). No validation of prefix/slug against PHP keywords. | probe P2, `php-wasm` 7.4 vs 8.3 | Open |
| W9 | Low | **Fresh theme/addon scaffolds fail their own checker** until `--name-fa` / `--description-fa` are passed (the name and description are untranslated, which is an ERROR). The handover message does not warn about it. | seen on first scaffold of theme and addon | Open |
| W10 | Low | **Stale constants.** Templates say `Tested up to: 6.9`; the environment ran WordPress 7.1.5. `__YEAR__` is hard-coded to `2026`. `Contributors:` receives the free-text author, but wordpress.org expects usernames. | template files | Open |
| W11 | Low | Every command uses `python3`; Windows users usually have `python` or `py`. | docs | Open (README notes it) |
| W12 | Info | **Glossary not native-reviewed.** e.g. `Contrast` -> `متضاد` reads as "opposite"; check before shipping. | `assets/fa-glossary.json` | Open |
| W13 | Info | `.po` merge keys on the exact `msgid`: rewording an English string drops its translation without marking it fuzzy. *(code reading, not tested)* | `i18n_tool.cmd_po` | Open |
| W14 | Info | Elementor addon code paths (`elementor/loaded`, widget registration, controls) were never executed. | no Elementor in sandbox | Open |

### One bug the audit looked for and did **not** find

A suspected `.mo` corruption on hand-edited, plural or CRLF `.po` files. Chased with three header styles,
LF and CRLF, plurals, contexts and escaped quotes: all correct. (The first failing run was a quoting mistake
in the test input, not in the tool.) It is now covered by a test.

---

## Recommendations, in order of value

1. **Ship the runtime runner with the skill** (move `benchmarks/runtime_test.py` + probe pattern into
   `scripts/`) and make Step 6 say: "if Node is available, run it". It is the only layer that caught a fatal.
2. **Close the checker's security gaps** (W3), starting with the cheap ones: `echo|print|printf` of calls and
   variables, any `$_POST/$_GET` read that is only `wp_unslash`-ed, `unserialize`, `include/require` with a
   variable, a handler (`admin_post_*`, `wp_ajax_*`, `save_post*`) in a file with no `current_user_can` **and**
   no nonce check, `__return_true` on a non-GET route. `benchmarks/grade.py` already has working versions of
   most of these to borrow.
3. **Let the language be a parameter** (`--lang`, default `fa_IR`, `--no-persian`), so an English-only or
   Arabic project can be packaged without `--skip-check` (W6).
4. **Add scaffolds for the three missing deliverables** or remove them from the description: a dynamic block
   (`block.json` + `render.php`) and an Elementor template JSON (W5; the child theme and a classic theme shipped in 1.3.0).
5. Validate `--prefix`/`--slug` against PHP reserved words; stop skipping `build/` for strings that come from
   PHP; make a missing font a warning in the final message, not a one-liner (W2/W7/W8).
6. Run the examples in CI against Playground so a Jalali-style regression cannot return.
7. Have a Persian-speaking WordPress user review `fa-glossary.json`.
