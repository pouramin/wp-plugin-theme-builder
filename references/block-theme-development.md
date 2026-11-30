# Block (Full Site Editing) themes and templates

Contents: 1 When to use · 2 Structure · 3 theme.json · 4 Templates & parts · 5 Patterns (where translatable text lives) · 6 Style variations · 7 Persian/RTL specifics · 8 Newer features · 9 Validation

The choice when no page builder is wanted (Site Editor, patterns, style variations). If the client edits with Elementor or sells on a marketplace, read `classic-and-child-themes.md` first: marketplace demos in a small study were Elementor-based, not block themes. Start from `scripts/scaffold.py block-theme` (templates for index, page, single, archive, search, 404; header/footer parts; hero/no-results/not-found patterns; Vazirmatn font; Persian translation). Add `--digits fa` for a Persian site whose numbers should show as Persian digits (adds a scoped "Vazirmatn FD" font family; `i18n-persian-rtl.md` section 6).

## 1. When block theme vs classic

Block theme: the user wants editable design in the Site Editor, patterns, style variations, and modern WordPress. Classic (`classic-and-child-themes.md`): the client needs PHP template logic everywhere, the Customizer, or a legacy plugin that requires it. If the user says "child theme of X", read the classic reference first; many parent themes are classic.

## 2. Structure

```
slug/
  style.css            header only + minimal extras
  theme.json           settings and styles (the design system)
  functions.php        text domain, enqueue; keep tiny
  templates/*.html     index (required), front-page, home, page, single, archive, search, 404, single-{cpt}, page-{slug}
  parts/*.html         header, footer, sidebar, post-meta...
  patterns/*.php       registered automatically from file headers
  styles/*.json        style variations (each has "title")
  assets/fonts|css|js|images
  languages/           fa_IR.po/.mo, slug.pot
  readme.txt  screenshot.png (1200x900)
```
Required for a valid block theme: `style.css` (header), `templates/index.html`. Everything else is optional but expected.

## 3. theme.json

Use `"version": 3` with `$schema`. Put design decisions here, not in CSS:
- `settings.layout` (contentSize/wideSize), `settings.color.palette`, `settings.typography.fontFamilies` + `fontSizes` (use `"fluid": true`), `settings.spacing.spacingSizes`, `appearanceTools`.
- `styles` (global), `styles.elements` (link, heading, button), `styles.blocks['core/…']` for per-block tweaks, `styles.css` only as a last resort.
- `customTemplates` for extra page templates; `templateParts` registers areas (header/footer/uncategorized).
- Fonts: bundled woff2 via `fontFace` and `"src": ["file:./assets/fonts/x.woff2"]`; no remote fonts.
- Colors: include sufficient contrast (4.5:1 text); define slugs once and use them via presets (`var(--wp--preset--color--primary)`).
- Names (`name`/`title`) are translatable via the text domain (extracted by `i18n_tool.py`).

## 4. Templates and parts

- Templates are block markup in `.html`. Keep them structural: template parts, `core/post-title`, `core/post-content`, `core/query`, navigation, search, etc.
- **Do not put visible literal text in `.html` files.** Anything a person reads (headings, "Nothing found", button labels) goes in a PHP pattern with `esc_html__()`; the template includes it with `<!-- wp:pattern {"slug":"slug/no-results"} /-->`. The checker warns about literal text nodes.
- Core blocks that have their own defaults (search label, pagination, comments) are already translated by WordPress, so leave those attributes unset.
- Use `layout` (`constrained`, `flex`) instead of fixed widths; `justifyContent` values `left/right` flip in RTL automatically only for flex `start/end` semantics, so prefer `space-between`/`center` and avoid hardcoded `"right"`.

## 5. Patterns

`patterns/name.php`:
```php
<?php
/**
 * Title: Hero
 * Slug: slug/hero
 * Description: ...
 * Categories: featured
 * Keywords: hero, banner
 * Viewport Width: 1280
 * Block Types: core/post-content      (optional)
 * Post Types: page                    (optional)
 * Inserter: no                        (hide helper patterns)
 */
defined( 'ABSPATH' ) || exit; ?>
<!-- wp:heading --><h2 class="wp-block-heading"><?php echo esc_html__( 'Heading', 'slug' ); ?></h2><!-- /wp:heading -->
```
Pattern title/description headers are translated through the theme text domain. Images: `<?php echo esc_url( get_theme_file_uri( 'assets/images/x.jpg' ) ); ?>`. Provide at least: hero, call-to-action, 3-column features, testimonial, footer, FAQ; localize their sample text.

## 6. Style variations

`styles/dark.json`: `{ "$schema": "...", "version": 3, "title": "Dark", "settings": { "color": { "palette": [...] } }, "styles": { ... } }`. Great for "multiple color schemes" requests. Persian-specific variant: same file with different `fontFamilies`/line-height if needed.

## 7. Persian / RTL specifics

- WordPress sets `dir="rtl"` and `body.rtl`; flex/grid/`constrained` layouts mirror automatically.
- Use logical CSS in `style.css` and in `styles.css`/block CSS (`margin-inline-start`, etc.).
- Navigation overlay, query pagination arrows, breadcrumbs: arrows are rendered by core blocks and mirrored by core. Custom arrow icons need `scaleX(-1)` in RTL.
- Set `lineHeight` ~1.8 and Vazirmatn in `styles.typography`; avoid `letterSpacing` on headings.
- If the site must look different per language, use `:lang(fa)` selectors rather than separate themes.
- Provide `Tags: rtl-language-support, translation-ready` in `style.css` for directory/metadata accuracy.

## 8. Newer features (check the target version first)

WordPress moves fast; the developer blog (developer.wordpress.org/news) lists changes monthly. Reported recently: responsive/adaptive block styles with configurable breakpoints in `theme.json`, per-viewport block visibility, pseudo-state (`:hover`, `:focus`) styling for some blocks, and an Accordion block. Use these only when the user's minimum WordPress version includes them, otherwise fall back to CSS media queries. When unsure, state the minimum version the theme requires in the headers (`Requires at least`).

## 9. Validation

- JSON valid (`check_project.py` parses it); open in the Site Editor and look for "Attempt block recovery" warnings (means the saved markup does not match what the block produces).
- Test templates for: home, a post with comments, a page, archive, search with and without results, 404, a very long title, a missing featured image.
- Test in Persian locale and in English; test with the Twenty-style demo content (Theme Unit Test data).
- Accessibility: skip link (core provides one), landmark roles via `tagName` (`header`, `main`, `footer`), heading order.
