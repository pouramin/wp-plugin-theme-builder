# wp-plugin-theme-builder

[![CI](https://github.com/pouramin/wp-plugin-theme-builder/actions/workflows/ci.yml/badge.svg)](https://github.com/pouramin/wp-plugin-theme-builder/actions/workflows/ci.yml)
![License: GPL-2.0-or-later](https://img.shields.io/badge/license-GPL--2.0--or--later-blue)
![Skill](https://img.shields.io/badge/agent%20skill-Claude%20%7C%20Codex%20%7C%20any%20agent-6f42c1)

**An agent skill that turns a plain-language request into a finished, installable WordPress plugin, block theme
or Elementor addon, with English source strings, a compiled Persian (`fa_IR`) translation and full RTL support.**

> «از توضیح ساده تا افزونه یا پوسته‌ی وردپرس آماده‌ی نصب، با ترجمه‌ی فارسی کامپایل‌شده و پشتیبانی راست‌به‌چپ.»

It is plain Markdown plus small, dependency-free Python scripts, so it works the same in Claude (Claude Code,
claude.ai, Desktop), OpenAI Codex, and any agent that can read files and run `python`.

---

## Why use it

A capable model can already write decent WordPress PHP. What it usually does **not** do, unprompted, is finish
the job for a Persian site. This skill closes that gap with *tooling*, then checks the result:

| Without the skill (measured) | With the skill |
|---|---|
| Hand-written Persian `.po`; WordPress only loads `.mo`, so **0 of 17 strings** appeared in Persian | `.pot` + `.po` + compiled `.mo` produced by a stdlib-only tool: **29 of 29** strings translated at runtime |
| No `.pot`; `theme.json` colour names and pattern titles stay English | Extracted with WordPress's own contexts and translated |
| No installable zip | `slug/` at the zip root; refuses to package while the checker reports errors |
| System font stack, nothing bundled | Vazirmatn bundled with its OFL licence (no third-party requests) |
| The obvious `IntlDateFormatter` Jalali code crashes on a default site (both builds did, and so did the skill's original recipe; **found by running it**) | Fixed in 1.1.0: timezone-safe recipe with a regression test |

Measured in real WordPress 7.1.5 / PHP 7.4 with `WP_DEBUG` on - details, caveats and how to re-run it are in
[`docs/BENCHMARK.md`](docs/BENCHMARK.md). An honest list of what the skill does **not** do well is in
[`docs/AUDIT.md`](docs/AUDIT.md).

## What you get

| Piece | Where | What it does |
|---|---|---|
| Workflow | [`SKILL.md`](SKILL.md) | 7 steps: understand -> architecture -> scaffold -> implement -> localise -> verify/package -> report. 10 rules that decide whether WordPress code is correct |
| Scaffolds | `assets/templates/` | **plugin** (settings page, shortcode, uninstall), **block-theme** (templates, parts, patterns, Vazirmatn), **classic-theme** (PHP templates that work with Elementor Theme Builder locations and without it), **child-theme**, **elementor-addon** (widget, dependency guard). Themes take `--digits fa` for Persian digits on Persian pages and `--motion` for scroll effects (reveals, image wipe, text reveal, counters, marquee, parallax, cursor, optional preloader; no library, RTL-aware, off for reduced motion) |
| i18n tool | `scripts/i18n_tool.py` | `.pot` -> `.po` merge -> `.mo` compile, with no `gettext`/WP-CLI. Extracts `__()`, `_x()`, `_n()`, `theme.json`, `block.json`, pattern and plugin headers |
| Checker | `scripts/check_project.py` | Fast static pass: headers, text domain, ABSPATH guard, escaping, REST `permission_callback`, RTL-unsafe CSS, translation completeness, placeholders, Persian orthography |
| Packager | `scripts/package_zip.py` | Installable zip, dev files excluded, runs the checker first |
| Design bridge | `scripts/tokens_to_theme_json.py` | Applies a contrast-checked token set from the companion skill [`ui-ux-design-engine`](https://github.com/pouramin/ui-ux-design-engine) to `theme.json` (palette, sizes, spacing, link/button styles, dark variation) |
| References | `references/` | Plugins, block themes, classic/child themes, Gutenberg blocks, Elementor, security, **Persian + RTL**, QA, other agents |
| Glossary | `assets/fa-glossary.json` | English -> Persian seed terms using WordPress-admin vocabulary |

## Install

**Claude Code** (all projects)

```bash
git clone https://github.com/pouramin/wp-plugin-theme-builder ~/.claude/skills/wp-plugin-theme-builder
```

```powershell
git clone https://github.com/pouramin/wp-plugin-theme-builder "$HOME\.claude\skills\wp-plugin-theme-builder"
```

Per project: clone into `<repo>/.claude/skills/wp-plugin-theme-builder`. Then just ask, for example
*"make me a WordPress plugin for customer testimonials, Persian and English"*, or run `/wp-plugin-theme-builder`.

**claude.ai / Claude Desktop** - build the minimal upload zip (skill files only, no examples) and add it under
*Settings -> Skills*:

```bash
python tools/build_release.py        # -> dist/wp-plugin-theme-builder-skill-1.1.0.zip
```

**OpenAI Codex** - copy or symlink the folder to `<repo>/.agents/skills/wp-plugin-theme-builder/`
(or your user skills directory). **Other agents** - see
[`references/using-in-other-agents.md`](references/using-in-other-agents.md) for an `AGENTS.md` snippet.

Requirements: Python 3.9+. Optional: `php` (extra lint), `npm` (the block-theme scaffold fetches the Vazirmatn
font through it).
**Windows:** the docs write `python3`; use `python` or `py -3` if that is what you have.

## Quick start (without an agent)

```bash
S=./scripts        # the skill's scripts folder

python $S/scaffold.py plugin --name "Acme Hello" --slug acme-hello --out ./build \
       --author "Acme" --description "Says hello." \
       --name-fa "سلام آکمی" --description-fa "سلام می‌کند."
python $S/i18n_tool.py all    ./build/acme-hello --lang fa_IR     # pot + merge po + compile mo
python $S/i18n_tool.py status ./build/acme-hello --lang fa_IR     # what still needs translating
python $S/check_project.py    ./build/acme-hello
python $S/package_zip.py      ./build/acme-hello --out ./dist     # -> dist/acme-hello-0.1.0.zip
```

Other scaffolds: `elementor-addon`, `block-theme`. Pass `--name-fa` / `--description-fa`, otherwise the checker
reports the plugin's own name as an untranslated string until you add it.

## See it work: before / after examples

[`examples/`](examples) holds two complete pairs built from the same prompts - one **without** the skill, one
**with** it - each with installable zips you can activate on a test site:

| Pair | Prompt in short | Before -> after (probe checks in WordPress, strings in Persian) |
|---|---|---|
| [`plugin-testimonials`](examples/plugin-testimonials) | Testimonials CPT, settings page, `[testimonials]`, REST, Jalali dates | 37/39, 0/17 -> **39/39, 29/29** |
| [`theme-persian-cafe`](examples/theme-persian-cafe) | Block theme for a bookshop cafe, patterns, bundled Persian font | 16/21, 0/20 -> **21/21, 20/20** |
| [`theme-persian-cafe/after-design-engine`](examples/theme-persian-cafe/after-design-engine) | The same theme with its palette, sizes and a dark variation generated by the companion design skill | **28/28**, 20/20 |
| [`theme-classic-elementor`](examples/theme-classic-elementor) | A classic theme (Elementor-ready, Persian digits) and a child theme of it, run with Elementor installed | **52/52** (child **53/53**; **48/48** with no builder) |

## Pairing with `ui-ux-design-engine` (optional)

[`ui-ux-design-engine`](https://github.com/pouramin/ui-ux-design-engine) is a companion skill for the *look*:
art direction, a contrast-measured token set, responsive / accessibility / RTL checks. This skill stays in charge of
files, i18n, security and packaging. When both are installed and the request is about design, `SKILL.md` hands the
design decisions over (the agent invokes the other skill by name; other agents read its `SKILL.md`), and the bridge
turns the result into a block theme:

```bash
python <ui-ux-design-engine>/scripts/generate_tokens.py --brand "#9a3412" --script arabic --out ./design-tokens
python scripts/tokens_to_theme_json.py ./design-tokens --theme ./build/my-theme     # writes theme.json + styles/dark.json
```

The bridge refuses to write anything with a text pair under 4.5:1, keeps your font families, layout and templates,
and is idempotent. Without the companion skill nothing changes. Mapping, rules and what is **not** verified (the
companion's rendered checks against a WordPress-served page were not tried):
[`references/design-hand-off.md`](references/design-hand-off.md).

## Known limitations

Stated up front; the evidence is in [`docs/AUDIT.md`](docs/AUDIT.md).

* The static checker caught **16 of 31** injected defects. It does not see an unescaped `echo func()`,
  `printf` into HTML, an `admin_post_` handler without nonce/capability, SQL built on an earlier line,
  `unserialize()`, and more. Run real WordPress when you can (recipe in `references/qa-and-delivery.md`).
* **5 of the 7** deliverable types have scaffolds (plugin, block theme, classic theme, child theme, Elementor addon).
  Gutenberg blocks and Elementor template JSON/kits are guidance only.
* The Elementor addon scaffold passes static checks and lints on PHP 7.4 but has **not been run with Elementor**.
* Persian is built in: an English-only project cannot be packaged without `--skip-check`.
* RTL appearance, the block editor and Persian wording have not been reviewed by a person.

## Repository layout

```
SKILL.md                  the skill (name + description front matter, workflow, rules)
references/               10 reference documents, loaded on demand
scripts/                  scaffold.py  i18n_tool.py  check_project.py  package_zip.py
assets/                   templates/{plugin,block-theme,elementor-addon}  fa-glossary.json
tests/                    45 self-tests (python -m unittest discover -s tests)
benchmarks/               scenarios, independent rubric, in-WordPress probe, mutation test, results
examples/                 before/after plugin and theme with installable zips
docs/                     AUDIT.md  BENCHMARK.md
tools/build_release.py    builds the minimal skill zip for claude.ai
```

The skill itself is `SKILL.md`, `references/`, `scripts/`, `assets/`. Everything else is evidence and tooling.

## Development

```bash
python -m unittest discover -s tests -v       # 45 tests, standard library only
python benchmarks/mutation_test.py            # which defects does the checker catch?
```

To re-run the in-WordPress benchmark you need Node 18+ and `npm i @wp-playground/cli @php-wasm/node
@php-wasm/universal`; see [`docs/BENCHMARK.md`](docs/BENCHMARK.md#reproduce).

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Contributions that close a gap listed in [`docs/AUDIT.md`](docs/AUDIT.md) are the most useful: first a failing
test or benchmark case, then the fix. Add a line to `CHANGELOG.md`.

## License

[GPL-2.0-or-later](LICENSE), matching the WordPress ecosystem and the headers the templates generate.
The bundled Vazirmatn font (fetched on demand) is under the SIL Open Font License; its `OFL.txt` is copied next
to it. Code you generate with the skill is yours.
