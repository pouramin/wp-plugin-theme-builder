# Market study: what do real WordPress themes and plugins look like?

Date: 2026-11-30. Goal: test the skill's assumptions against products people actually buy, and turn the gaps into
concrete skill changes. This is a **small, read-only look at public demos**, not a survey. No account, login,
download, purchase or bot-check bypass was involved, and nothing from the products is copied: the repo keeps counts,
not code, markup, CSS, text or screenshots, and product names are replaced by IDs (`P01`-`P13`).

Follow-up on motion and loading effects: [`MOTION-STUDY.md`](MOTION-STUDY.md).

## Method

* Catalogues: the Persian marketplaces rtl-theme.com and zhaket.com, and Envato Elements (WordPress).
  **ThemeForest was not studied**: it sits behind a Cloudflare bot check, which I did not try to get around.
* Sample (13 demos): 6 best-selling themes by visible sales count on rtl-theme (shop, news, multipurpose, corporate),
  2 themes and 2 plugin demos from zhaket's front page, 3 Envato Elements themes (travel, legal, salon).
  Chosen by sales rank or featured position and spread across categories, **not random**.
* One script, `benchmarks/market/fingerprint.js`, run unchanged on every demo. It reads the loaded DOM and the public
  stylesheets the page already loads, and returns counts and flags. Numbers: `benchmarks/market/aggregate.py`.
* Questions fixed beforehand: block theme or builder? child theme / companion plugin? how is RTL done? which fonts and
  from where? Persian digits and Jalali? page weight and a few accessibility signals?

## Read this first

* Demos are **showcases** stuffed with sample content, not production sites, and are built to sell. Weight and markup
  say little about what a client site would look like.
* 9 of the 13 are real WordPress theme front ends; 4 are not (1 JavaScript SPA, 2 static plugin landing pages, 1 static
  theme preview). Percentages below are therefore out of 9 (themes) or 7 (Persian RTL themes). Tiny samples.
* Everything is **front end only**. Admin options, demo importers, update mechanisms, code quality and licensing are
  invisible. Plugin lists are a lower bound (only plugins that enqueue assets show up).
* Marketplaces select for what sells to site owners who use page builders. That is a market, not "best practice".
* Persian font **licences were not checked**.

## Findings

### 1. Architecture: builders, not block themes

| 9 WordPress theme front ends | Count |
|---|---|
| Block theme (`.wp-site-blocks`) | **0** |
| Elementor | **8** |
| WPBakery | 1 |
| WooCommerce active | 7 |
| Child theme visible | 1 |
| Vendor-specific plugins alongside the theme (my judgement from plugin slugs) | 3 |
| Plugins that enqueue assets: median / max | 3 / 14 |

Vendor-declared compatibility in the titles of 5 Envato Elements theme pages: Bootstrap 5, Elementor 3,
WooCommerce 3, WPML 3, Gutenberg 2, **Block Editor 1**. Envato Elements publishes no facet counts, so there is no
better number. rtl-theme's top-selling visible items are 8 of 15 shop / multipurpose themes, and its taxonomy is
shop, multipurpose, corporate, news, personal, portfolio, single page, blog, medical, e-learning, restaurant, creative.

### 2. RTL is done with overrides, not logical CSS (7 Persian RTL themes)

| | |
|---|---|
| `dir="rtl"` + `body.rtl` | 7 of 7 |
| The **theme's own** stylesheets: more physical than logical declarations | 6 of 7; 2 of 7 contain no logical property at all |
| The theme ships its own RTL stylesheet | 5 of 7 (median 1 file, max 6) |
| `html lang` missing, or `fa_IR` with an underscore | 2 of 7 |

How this was measured matters. A first pass counted the first 14 stylesheets in document order, which include Elementor,
WooCommerce and WordPress core CSS, and reported a median of 4 RTL files and up to 18 on one page: mostly WordPress's own
`-rtl.css` replacement for plugins, **not the theme author's work**. The table above re-measured each theme's own
stylesheets only (`/wp-content/themes/`); the conclusion held, the numbers shrank.

The skill's "logical CSS only" rule is ahead of the market, which is fine for new code. One theme (P07) is logical-first
(130 logical vs 5 physical declarations) and ships **no** RTL stylesheet, so the approach works in the wild. What real
products mostly do, and what the skill documents less, is *integrating* physical-CSS code: `rtl.css` / `-rtl.css`,
`body.rtl` overrides, `wp_style_add_data( $handle, 'rtl', 'replace' )`.

### 3. Fonts: self-hosted Persian fonts, almost never Vazirmatn

| 7 Persian RTL themes | |
|---|---|
| Self-hosted Persian font that is not Vazirmatn | 7 of 7 |
| Google Fonts or other font CDN | **0 of 7** |
| A "FaNum" font build in the family name (Persian digits drawn for 0-9) | 3 of 7 |
| Any third-party host at all | 2 of 7 |

Vazirmatn appears only on the SPA and the two plugin landing pages (3 of 13). Zero CDN fonts on Persian demos supports
the skill's "bundle locally" rule (it also avoids depending on hosts that may be filtered; I did not measure that); the Envato English
demos all use Google Fonts. **Verified for this study:** Vazirmatn (OFL) ships an official *Farsi-Digits* build
(`Vazirmatn FD`, 9 static weights as woff2) that the block-theme scaffold does not use.

### 4. Persian content signals

Jalali month names occur in the visible text of 5 of 7 Persian themes (could be sample content as well as formatted dates;
not checked). **Digits:** Persian *Unicode* digits in prices appear only in P07. Two shops (P01, P05) show Persian-looking
digits through a "FaNum" font, which draws Latin 0-9 as Persian glyphs, so a count of Unicode digits misses what their
visitors see; the other shops show Latin digits. This is why the font-level option in proposal 2 matters. The skill
defaults Jalali to *off*.

### 5. Weight and basic accessibility (9 WordPress themes)

Requests: median 91 (35 to 173). Transferred: median about 2.1 MB where visible. DOM: median 2,541 nodes, max 7,012.
No `<h1>` on the home page: **6 of 9**. No `<main>` landmark: 3. A skip link: 2. A skill-built theme is already far lighter
and more accessible than these demos, so this is positioning, not a gap to close.

Libraries: jQuery loads on 9 of 9 WordPress themes and Swiper on 7 of 9, which backs the skill's existing advice to pass
`rtl: is_rtl()` to sliders.

### 6. Plugins cannot be studied from demos

Both plugin demos (P09, P10) are static marketing pages: 3 and 7 requests, no `wp-content` at all, Vazirmatn. A plugin's
structure lives in its admin screens (behind a login I did not use) and in paid code. **The idea works for themes'
front ends, not for plugin internals.** For plugins, the open-source directory is the right source (see next steps).

### 7. Something new: a JavaScript SPA theme

P08 markets itself as a SPA WordPress theme: 15 requests, 550 DOM nodes, no standard asset paths, Vazirmatn. The skill
has no coverage of headless / SPA themes; one data point, noted only.

## What this changes in the skill (proposals, ranked)

Each maps to a skill file or an item in `docs/AUDIT.md`. **Proposals 1 and 2 were implemented in 1.3.0** (see `CHANGELOG.md`); 3, 4 and 5 are still open.

| # | Proposal | Evidence | Touches |
|---|---|---|---|
| 1 | Stop assuming "design = block theme". Ask once when the theme is for a client or to be sold: *Elementor-based classic theme, or block theme?* Add a classic/child theme scaffold that supports Elementor header/footer locations | 0 of 9 block themes, 8 of 9 Elementor | `SKILL.md` Step 1, `classic-and-child-themes.md`, `elementor-addons.md`, scaffolds; **closes AUDIT W5** |
| 2 | `scaffold.py block-theme --digits fa` bundling Vazirmatn FD (verified present), and a reference note on the "FaNum" approach and its trade-off (it changes *every* digit, including phone numbers and codes in English text) | 3 of 7 use a Persian-digits font; the FD build exists | `scaffold.py`, `i18n-persian-rtl.md` section 6 |
| 3 | Default Jalali dates **on** when the site locale is `fa_IR` (with the Gregorian fallback from the recipe), off otherwise | month names in 5 of 7 (caveat above) | `SKILL.md` Step 1 table, `i18n-persian-rtl.md` section 6. Block-theme date blocks need a filter or a Jalali plugin such as Parsidate (the `intl` recipe covers plugin output only) |
| 4 | An "integrating physical-CSS code in RTL" playbook (`rtl.css`, `wp_style_add_data`, `body.rtl` overrides) and a `language_attributes()` check for classic themes | 6 of 7 physical-first theme CSS, 2 of 7 bad `lang` | `i18n-persian-rtl.md` section 4, `check_project.py` |
| 5 | A note on the *theme plus companion plugin* pattern (CPTs, shortcodes, importer in a plugin) | 3 of 9 (judgement) | `plugin-development.md`, `block-theme-development.md` |
| 6 | **Keep** (supported by the data): bundle fonts locally, Vazirmatn as the licence-safe default, no CDN | 0 of 7 CDN fonts; licences of the popular alternatives unverified | none |

## Suggested next study (better value than more demos)

Run the skill's checker and the independent grader on 10 popular **GPL plugins from wordpress.org**, including Persian
ones such as WP-Parsidate and Persian WooCommerce. Open-source code can be read legitimately, and it measures
something the demos cannot: the checker's false-positive rate on real-world code, which `docs/AUDIT.md` still lacks.

## Reproduce

`benchmarks/market/README.md`. The script and the aggregation are in the repo; the demo list (`sample.txt`) is kept
out of git because it names commercial products.
