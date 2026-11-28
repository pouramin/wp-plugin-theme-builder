# Gutenberg blocks

Contents: 1 Choosing · 2 Block anatomy · 3 Dynamic (PHP-rendered) blocks · 4 Build tooling · 5 i18n & RTL · 6 Interactivity · 7 Tests

## 1. Choose the lightest tool

| The user wants | Build |
|---|---|
| Reusable layout/content they can edit | **Pattern** (theme or plugin PHP file) - no JS |
| Output from data (query, API, settings) | **Dynamic block** with `render.php` |
| Rich editing UI inside the editor | Block with editor JS (`edit`), `save` or dynamic |
| Front-end interactivity (tabs, accordion, filters) | Block + **Interactivity API** |
| Works in classic editor too | Shortcode (and optionally wrap in a block) |

## 2. Anatomy

```
my-block/
  block.json
  edit.js  save.js (static only)  view.js  render.php (dynamic)
  style.scss (front+editor)  editor.scss  index.js
```
`block.json` (apiVersion 3):
```json
{
  "$schema": "https://schemas.wp.org/trunk/block.json",
  "apiVersion": 3,
  "name": "myp/notice",
  "version": "0.1.0",
  "title": "Notice",
  "category": "widgets",
  "icon": "megaphone",
  "description": "Show a highlighted notice.",
  "keywords": ["alert", "message"],
  "textdomain": "slug",
  "attributes": { "message": { "type": "string", "default": "" } },
  "supports": { "html": false, "align": ["wide", "full"], "color": { "background": true, "text": true }, "spacing": { "padding": true } },
  "editorScript": "file:./index.js",
  "style": "file:./style-index.css",
  "editorStyle": "file:./index.css",
  "render": "file:./render.php"
}
```
`title`, `description`, `keywords` are translatable through `textdomain` (the i18n tool extracts them with contexts `block title`, etc.). Namespace the block (`myp/notice`), keep `supports` generous so users get color/spacing/typography controls for free.

Register: `add_action( 'init', fn() => register_block_type( __DIR__ . '/build/notice' ) );` For many blocks, WordPress 6.7+ offers a blocks manifest (`wp_register_block_types_from_metadata_collection()` with `build/blocks-manifest.php` produced by `wp-scripts`) which is faster.

## 3. Dynamic blocks

`render.php` receives `$attributes`, `$content`, `$block`. Output through `get_block_wrapper_attributes()` and escape late:
```php
<?php defined( 'ABSPATH' ) || exit; ?>
<div <?php echo get_block_wrapper_attributes(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- core returns escaped attributes. ?>>
	<?php echo esc_html( $attributes['message'] ); ?>
</div>
```
Dynamic blocks never go stale when the markup changes (no block-validation errors), which is why they are the default for anything that is not pure static content.

## 4. Build tooling

- Scaffold: `npx @wordpress/create-block@latest my-block --namespace myp --variant dynamic` (needs Node/npm; works offline-hostile networks poorly, so say if the registry is unreachable).
- Build/dev: `npm run build`, `npm run start` (wp-scripts, webpack). Commit `build/` only in the shipped zip, never `node_modules`.
- No-build option for very simple cases: hand-written ES5 using `wp.blocks`, `wp.element`, `wp.blockEditor` globals with `wp-blocks` etc. as dependencies; acceptable for one tiny block, brittle for more.

## 5. i18n and RTL for blocks

- JS strings: `import { __ } from '@wordpress/i18n'; __( 'Text', 'slug' )`.
- Register script translations after registering the block:
  `wp_set_script_translations( generate_block_asset_handle( 'myp/notice', 'editorScript' ), 'slug', plugin_dir_path( __FILE__ ) . 'languages' );`
- JS translations use JSON files named `slug-fa_IR-<md5 of script path>.json`; generate with WP-CLI: `wp i18n make-json languages --no-purge`. Without WP-CLI, PHP-side (render.php, block.json) strings still translate through the `.mo`; mention the limitation for editor-side strings.
- `@wordpress/scripts` outputs `style-index-rtl.css` / `index-rtl.css` automatically; WordPress picks them on RTL. Still write logical CSS.
- Mirror arrow icons in RTL, and use `useBlockProps()` so alignment classes work in both directions.

## 6. Interactivity API (front-end behaviour)

Add `"supports": { "interactivity": true }`, `"viewScriptModule": "file:./view.js"`, and `data-wp-interactive`, `data-wp-on--click`, `data-wp-bind--hidden` attributes in `render.php`, with `store( 'myp/notice', { state, actions } )` in `view.js`. It is server-rendered, cheap, and RTL-neutral. Check the current Interactivity API docs for syntax for the target WordPress version.

## 7. Tests

Open the block in the editor (insert, edit, undo, duplicate, change alignment/colors), switch to Code editor view, reload to confirm no validation error, check front-end output, and test in Persian RTL.
