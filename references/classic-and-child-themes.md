# Classic themes, Elementor, and child themes

Contents: 1 Which architecture · 2 Classic theme scaffold · 3 Working with Elementor · 4 Child themes · 5 Pitfalls found by running them · 6 Verifying

## 1. Which architecture

| The site owner / client | Build |
|---|---|
| Edits visually with **Elementor** (or another page builder), buys or sells themes on a marketplace, wants a header/footer builder | **Classic theme** (`scaffold.py classic-theme`): PHP templates that hand the header, footer, single, archive and 404 layouts to Elementor when it is there |
| Wants the Site Editor, no page-builder dependency, a very light site | **Block theme** (`block-theme-development.md`) |
| Already runs a theme and wants to change it | **Child theme** (`scaffold.py child-theme --parent <folder>`) |

Why this is a question and not a default: in a small look at 9 marketplace theme demos, 8 were built on Elementor and none on block themes (study: `docs/MARKET-STUDY.md` in the project repository). Marketplaces select for page-builder buyers; a developer-controlled site may still prefer a block theme. Ask once; if nobody can answer, a request that mentions Elementor, a page builder, a visually-editing client or a marketplace gets the classic theme, anything else the block theme.

## 2. Classic theme scaffold

```bash
python3 $SKILL/scripts/scaffold.py classic-theme --name "Acme Classic" --slug acme-classic --out ./build \
        --name-fa "..." --description-fa "..." [--digits fa]
```
What you get: `style.css` (header, bundled Vazirmatn `@font-face`, **logical CSS only**, screen-reader and skip-link helpers), `functions.php` (theme supports, menus, one sidebar, enqueue), `header.php footer.php index.php single.php page.php archive.php search.php 404.php comments.php sidebar.php`, `template-parts/`, `inc/elementor.php`, `readme.txt`, and `languages/` with Persian already translated for every string it contains. `--digits fa` adds the Persian-digits font (see `i18n-persian-rtl.md` section 6).

Template rules the scaffold follows: `language_attributes()`, `wp_head()`, `wp_body_open()`, `wp_footer()`, a skip link and one `<main id="content">`, exactly one `<h1>` per view, every visible string in `esc_html__()` / `esc_html_e()`, output escaped late. The checker warns about visible text typed straight into a PHP template, because a `.po` file cannot translate it.

Add what the project needs: a `theme.json` for the editor palette (hybrid theme), `add_editor_style()`, `inc/customizer.php`, `content-{post-type}.php` for a custom post type (`get_template_part( 'template-parts/content', get_post_type() )` already looks for it). `rtl.css` is only needed for physical-CSS code you cannot rewrite; register third-party RTL files with `wp_style_add_data( $handle, 'rtl', 'replace' )`.

## 3. Working with Elementor

The scaffold works the same with Elementor free, Elementor Pro, another builder, or none.

* **Theme Builder locations (Elementor Pro).** `inc/elementor.php` registers all core locations on `elementor/theme/register_locations`. Each template starts with `if ( ! prefix_do_location( 'header' ) ) :` and ends with `endif;`. `prefix_do_location()` calls `elementor_theme_do_location()` when it exists and returns whether Elementor printed the layout, so the theme prints its own markup only as the fallback. Locations used: `header`, `footer`, `single` (single posts, pages and 404), `archive` (blog, archives, search).
* **Canvas and Full Width page templates** need no code from the theme; Elementor supplies them.
* **Header and footer without Elementor Pro:** the theme's own header/footer, nav menus (`primary`, `footer`) and sidebar.
* **Elementor addons** (widgets, controls) are plugins: `elementor-addons.md`. Keep behaviour in a plugin and look in the theme.
* **Fonts set in Elementor override the theme.** If a client picks a font in Elementor's Site Settings (or a widget's typography), Elementor's own CSS wins over the theme's font stack, and with it the scoped Persian-digits font from `--digits fa`. Tell the client to leave Site Settings typography on "Default" for Persian pages, or to choose the bundled Vazirmatn FD there.
* Do not require Elementor Pro, do not bundle it, and never print `elementor_theme_do_location()` output without the fallback.

## 4. Child themes

```bash
python3 $SKILL/scripts/scaffold.py child-theme --name "Acme Child" --slug acme-child --parent acme-classic --out ./build
```
You get `style.css` with `Template: <parent folder name>` (it must equal the parent's **folder name**), `functions.php` that loads the child's text domain (`load_child_theme_textdomain`) and enqueues styles in the right order, and `languages/` for the child's own strings. No `index.php`: templates are inherited. Check whether the parent is a block theme (`theme.json` and `templates/*.html`); then the child overrides block templates and `theme.json` keys instead of PHP files.

Override a template by copying it with the same relative path; override a function only if the parent wraps it in `if ( ! function_exists() )`; otherwise use hooks and filters. Never edit the parent. For Persian, ship the child's own `fa_IR` strings; add `fa_IR` for the parent's text domain with a `gettext` filter only as a last resort (prefer the parent's own translation file).

## 5. Pitfalls found by running them

* **A parent must not enqueue `get_stylesheet_uri()`.** With a child active it returns the *child's* `style.css`, so the child's CSS loads under the parent's handle, before the parent's own stylesheet. Parents enqueue `get_template_directory_uri() . '/style.css'`; the child enqueues `get_stylesheet_uri()` with the parent's handle as a dependency (the scaffolded child does this and falls back to loading the parent's file for any other parent). Found by the runtime test: the parent's CSS came after the child's.
* **`header.php` is loaded with `require_once`.** A test that renders several views in one PHP request silently drops the header after the first. Render one view per request.
* **`the_title()` prints the stored title.** That is WordPress's convention: titles are kses-filtered on save for every user without `unfiltered_html`. The visitor-controlled input in a theme is the search query: print it with `esc_html( get_search_query( false ) )`.
* **Aligned images:** `.alignleft` / `.alignright` mean *start* / *end* in the scaffold's CSS so they mirror in RTL.
* Dates from `get_the_date()` are Gregorian. A block theme or a classic theme needs a filter or a Jalali plugin (Parsidate) for Jalali dates.

## 6. Verifying

`check_project.py` (child themes need no `index.php`; classic templates are scanned for untranslatable text), then real WordPress with Elementor installed (`qa-and-delivery.md`; the runtime probe renders home, single, page, category, search, empty search and 404, checks the skip link, `<main>`, one `<h1>`, `lang`, the menu, comments, escaping of the search query, parent-before-child stylesheet order, and Elementor's Canvas template). **Not exercised without Elementor Pro:** the Theme Builder location path. Say so in the report.
