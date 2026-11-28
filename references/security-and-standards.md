# Security and coding standards

Contents: 1 Data handling · 2 Authorization · 3 Database · 4 Files, HTTP, secrets · 5 Coding standards · 6 wordpress.org guideline highlights

## 1. Sanitize in, validate, escape out

| Data | Sanitize on input | Escape on output |
|---|---|---|
| Plain text | `sanitize_text_field( $v )` | `esc_html( $v )` |
| Textarea | `sanitize_textarea_field( $v )` | `esc_html()` + `nl2br()` or `wpautop( esc_html() )` |
| Rich HTML | `wp_kses_post( $v )` | `wp_kses_post( $v )` |
| Integer / ID | `absint( $v )` | `absint()` / `(int)` |
| Float | `(float) $v` after validation | `esc_html( number_format_i18n() )` |
| Email | `sanitize_email()` + `is_email()` | `esc_html()` |
| URL | `esc_url_raw( $v )` | `esc_url( $v )` |
| HTML attribute | n/a | `esc_attr( $v )` |
| Inline JS data | n/a | `wp_json_encode()` / `wp_add_inline_script()` / `wp_localize_script()` |
| Slug/key | `sanitize_key()`, `sanitize_title()` | `esc_attr()` |
| Enum | `in_array( $v, $allowed, true ) ? $v : $default` | `esc_html()` |
| Persian numeric input | convert digits first (see i18n reference) then `absint()` | |

- Escape **late** (at the echo), not when saving. Escaping on save double-encodes and still leaves other output paths unsafe.
- `$_POST`/`$_GET` values: `isset()` check, `wp_unslash()`, then sanitize. (The Settings API already unslashes before calling your sanitize callback; do not unslash twice.)
- In JS, set text with `textContent`, not `innerHTML`, unless the HTML comes from a trusted, escaped source.

## 2. Authorization

- **Capability**: `current_user_can( 'manage_options' )` (or a narrower capability) before any admin action, AJAX handler, REST callback that changes data.
- **Nonce** for forms and AJAX: `wp_nonce_field( 'myp_save', 'myp_nonce' )` / `check_admin_referer( 'myp_save', 'myp_nonce' )`; AJAX: `check_ajax_referer( 'myp_ajax', 'nonce' )`. Nonces prove intent (anti-CSRF); they are not authorization.
- **REST**: every route has `permission_callback`. Public data may use `'__return_true'` explicitly; never omit it. Validate with `args` (`type`, `required`, `sanitize_callback`, `validate_callback`).
- `wp_ajax_nopriv_*` exposes the action to anonymous visitors; add only when intended, and rate-limit/validate strictly.
- Redirect with `wp_safe_redirect()` + `exit`.
- Treat multisite super-admin vs site-admin differences (`is_multisite()`, `manage_network_options`) if relevant.

## 3. Database

- Always `$wpdb->prepare( 'SELECT ... WHERE id = %d AND name = %s', $id, $name )`. `LIKE` needs `$wpdb->esc_like()`.
- Prefer core functions (`WP_Query`, `get_option`, `update_post_meta`) over custom SQL.
- Custom tables: create with `dbDelta()` on activation, `$wpdb->prefix`, `$wpdb->get_charset_collate()`, store a schema version option for upgrades.
- Options: `add_option( $name, $value, '', false )` for large/rarely-read values (no autoload).
- Uninstall removes options, custom tables, transients, scheduled events.

## 4. Files, HTTP, secrets

- Uploads: `wp_handle_upload()`, `wp_check_filetype_and_ext()`, restrict MIME types; never trust file names; store under `wp_upload_dir()`.
- Outgoing HTTP: `wp_remote_get/post()` with timeouts; for user-supplied URLs use `wp_safe_remote_get()` (SSRF protection); check `is_wp_error()` and response code; cache results in transients.
- Secrets/API keys: stored in options (not in code, not in JS), shown masked, never logged. Allow a `wp-config.php` constant override.
- No `eval`, `create_function`, dynamic `include` of user input, `unserialize()` on untrusted data (use JSON).
- Never call remote servers for code or auto-update outside WordPress's updater; no telemetry without explicit opt-in and disclosure in `readme.txt`.

## 5. Coding standards (WordPress Coding Standards)

- PHP: tabs, Yoda-optional but consistent, spaces inside parentheses `if ( $x ) {`, `array()` or `[]` consistently, snake_case functions and variables, `Class_Name` with underscores, files `class-foo-bar.php`, full docblocks on classes/functions.
- Prefix all globals (functions, constants, options, transients, post types ≤ 20 chars, shortcodes, hooks, script/style handles). Namespaces in addition for classes.
- Hooks you add: prefix the name (`myp_before_render`); document with `@since`/params; provide filters for output users may want to change.
- JS: use `@wordpress/scripts` lint (`npx wp-scripts lint-js`); CSS: `wp-scripts lint-style`.
- Run PHPCS when possible: `phpcs --standard=WordPress <dir>` (install with Composer: `wp-coding-standards/wpcs`, `phpcompatibility/phpcompatibility-wp`).
- Compatibility: don't use syntax above the declared `Requires PHP` (PHP 7.4 → no `match`, no union types, no `str_contains`, no nullsafe `?->`; WordPress provides polyfills for `str_contains`, `str_starts_with`, `str_ends_with` since 5.9 but test anyway).
- Accessibility: labels for inputs, visible focus, 4.5:1 contrast, keyboard operability, `aria-*` only when native HTML cannot do it.
- Performance: no queries in loops, `no_found_rows => true` / `fields => 'ids'` when counts/objects are not needed, transients or object cache for expensive work, load assets conditionally.

## 6. wordpress.org guideline highlights (apply even to private plugins)

GPL-compatible license for everything bundled; no obfuscated code; no "trialware" that cripples features; no tracking without opt-in; no external code/CDN dependencies for functionality; no admin hijacking (spam notices, dashboard takeovers); respect trademarks in names/slugs (use "for Elementor", not "Elementor <something>" implying official status); readme.txt and headers accurate; do not bundle libraries WordPress already ships (jQuery, PHPMailer, etc.); bundle third-party libs with their license files and namespace-prefix them (Strauss/PHP-Scoper) to avoid version conflicts.
