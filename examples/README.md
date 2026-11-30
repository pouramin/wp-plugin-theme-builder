# Examples: the same request, built twice

Each folder holds a **before** (written by hand, no skill) and an **after** (built by following `SKILL.md`),
from the identical prompt in [`../benchmarks/scenarios/`](../benchmarks/scenarios).
Results and the honest caveats: [`../docs/BENCHMARK.md`](../docs/BENCHMARK.md).

```
plugin-testimonials/                       theme-persian-cafe/
  before/fa-testimonials/   (no zip)         before/chai-ketab/        (no zip)
  after/fa-testimonials/                     after/chai-ketab/
  after/dist/fa-testimonials-0.1.0.zip       after/dist/chai-ketab-0.1.0.zip
```

## A third variant: the café theme restyled by the companion design skill

`theme-persian-cafe/after-design-engine/` is the *after* theme with its palette, font sizes, spacing, link/button
styles and a **Dark** style variation generated from tokens (`design-tokens/`, made with
`ui-ux-design-engine`'s `generate_tokens.py --brand "#9a3412" --preset scandinavian --script arabic`) and applied with
`scripts/tokens_to_theme_json.py`. It passes 28/28 checks in real WordPress (21 shared + 7 about the variation, preset
variables and translated names). Look at it in the Site Editor: Styles -> Browse styles -> Dark.

## A fourth variant: a classic, Elementor-ready theme and its child

`theme-classic-elementor/` holds `chai-ketab-classic` (built with `scaffold.py classic-theme ... --digits fa`) and
`chai-ketab-classic-child` (`child-theme --parent chai-ketab-classic`), with zips in `dist/`. They were run in real
WordPress with Elementor installed from wordpress.org: **52/52** for the theme, **53/53** for the child (parent stylesheet
first, templates inherited), **48/48** with no builder. Not exercised: Elementor Pro's Theme Builder locations (Pro is not
installable here), so only the plain fallbacks ran. With Pro, the Theme Builder can replace the header, footer, single,
archive and 404 layouts.

## What differs

| | before | after |
|---|---|---|
| Plugin structure | one file of functions | namespaced classes (`Plugin`, `Post_Type`, `Meta_Box`, `Settings_Page`, `Shortcode`, `Rest_Api`, `Query`, `Format`) |
| Translations | hand-written `fa_IR.po` only | `.pot` + `.po` + compiled `.mo` |
| Theme font | system stack | Vazirmatn variable `woff2` + `OFL.txt` bundled via `theme.json` |
| Theme `theme.json` names / pattern titles | English only | extracted with contexts, translated |
| Delivery | folder | folder + installable zip (`slug/` at the root) |

What does **not** differ: nonces, capability checks, escaping, REST `permission_callback`, uninstall cleanup.

## Try them

1. Install the zip from `after/dist/` on a **test** site (Plugins -> Add New -> Upload, or Appearance ->
   Themes -> Add New -> Upload), or mount the folder from `before/`.
2. Plugin: add a Testimonial, put `[testimonials count="5"]` on a page, open *Settings -> Testimonials*, and
   enable Jalali dates and Persian digits. Switch the site language to Persian (Settings -> General) to see the
   translation and RTL layout.
3. Theme: activate, open the Site Editor, insert the *Hero*, *Menu* and *Contact* patterns.

Jalali dates need PHP's `intl` extension; without it the plugin falls back to Gregorian and says so on the
settings page.

## Both builds had one bug in common

The first runs crashed on the Jalali shortcode on a fresh site (timezone `+00:00`). Both builds, and the skill's
own reference recipe, carry the same fix now. The pre-fix results are kept in
`../benchmarks/results/runtime_A_*_round1.json` as evidence.

## Not verified

RTL rendering in a browser; the block editor (pattern/markup validation); installs on MySQL (the runtime tests
used WordPress Playground, which uses SQLite); the Persian wording was not reviewed by a native speaker.
