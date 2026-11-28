# Plugin development patterns

Contents: 1 Layout · 2 Lifecycle · 3 Common features (CPT, settings, REST, AJAX, cron, DB, shortcode, assets) · 4 Admin UX · 5 WooCommerce notes · 6 Multisite

Start from `scripts/scaffold.py plugin`. It gives: main file with headers + autoloader, `includes/class-plugin.php` (singleton wiring), `class-settings-page.php` (Settings API), `class-shortcode.php` (late-escaped output + conditional CSS), `uninstall.php`, `readme.txt`, logical-CSS assets.

## 1. Layout

```
slug/
  slug.php               headers, constants, autoloader, bootstrap only
  uninstall.php
  readme.txt
  includes/class-*.php   one class per file; Foo_Bar -> class-foo-bar.php
  admin/ public/         optional split when the plugin grows
  assets/css|js|fonts|img
  languages/             .pot .po .mo
  templates/             PHP view files that can be overridden by themes (optional)
```
Keep the main file thin. Business logic lives in classes that register their own hooks in a `hooks()` method; this keeps each feature testable and deletable.

## 2. Lifecycle

- **Activation** (`register_activation_hook`): create tables (`dbDelta`), add default options (`add_option`, never overwrite), register CPTs then `flush_rewrite_rules()`, schedule cron. No output, no heavy work.
- **Deactivation**: unschedule cron, flush rewrite rules. Do not delete user data.
- **Uninstall** (`uninstall.php` or `register_uninstall_hook`): delete options, tables, transients, user meta. Check `WP_UNINSTALL_PLUGIN`. Offer a "delete data on uninstall" setting if data is valuable.
- **Upgrades**: store `myp_db_version`; on `plugins_loaded` compare with the code version and run migrations once.

## 3. Common features

### Custom post type + taxonomy
```php
add_action( 'init', function () {
	register_post_type( 'myp_book', array(
		'labels'       => array(
			'name'          => __( 'Books', 'slug' ),
			'singular_name' => __( 'Book', 'slug' ),
			'add_new_item'  => __( 'Add new book', 'slug' ),
			// ...all labels, so the Persian admin is fully translated
		),
		'public'       => true,
		'show_in_rest' => true,                 // block editor + REST
		'menu_icon'    => 'dashicons-book',
		'supports'     => array( 'title', 'editor', 'thumbnail', 'excerpt', 'custom-fields' ),
		'has_archive'  => true,
		'rewrite'      => array( 'slug' => 'books' ),
	) );
} );
```
Post type keys ≤ 20 chars, prefixed, lowercase. Flush rewrite rules only on activation/deactivation.

### Settings
Use the Settings API as in the scaffold (`register_setting` with `sanitize_callback`, sections, fields). For many fields or a React admin app, store as one array option and expose a REST endpoint with `permission_callback => current_user_can('manage_options')`.

### REST endpoint
```php
add_action( 'rest_api_init', function () {
	register_rest_route( 'myp/v1', '/items/(?P<id>\d+)', array(
		'methods'             => WP_REST_Server::READABLE,
		'callback'            => 'myp_rest_get_item',
		'permission_callback' => function () { return current_user_can( 'edit_posts' ); },
		'args'                => array( 'id' => array( 'validate_callback' => 'is_numeric', 'sanitize_callback' => 'absint' ) ),
	) );
} );
```
Return `WP_REST_Response`/`WP_Error` with proper status; never echo.

### AJAX (admin-ajax) - prefer REST for new code
Handler checks `check_ajax_referer()` + capability, returns `wp_send_json_success()/error()`. Pass nonce and URL to JS with `wp_add_inline_script( $handle, 'window.myp = ' . wp_json_encode( $data ) . ';', 'before' )` or `wp_localize_script`.

### Scheduled tasks
`wp_schedule_event( time(), 'daily', 'myp_daily' )` on activation after `wp_next_scheduled()` check; `wp_clear_scheduled_hook( 'myp_daily' )` on deactivation. WP-Cron is traffic-triggered; for exact timing tell the user to use a real cron hitting `wp-cron.php`.

### Custom table
```php
global $wpdb;
$table   = $wpdb->prefix . 'myp_logs';
$charset = $wpdb->get_charset_collate();
require_once ABSPATH . 'wp-admin/includes/upgrade.php';
dbDelta( "CREATE TABLE {$table} (
	id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
	created_at datetime NOT NULL,
	message text NOT NULL,
	PRIMARY KEY  (id)
) {$charset};" );   // two spaces after PRIMARY KEY: dbDelta requirement
```

### Shortcode / dynamic output
Return strings (never echo), escape late, register styles on `wp_enqueue_scripts` and enqueue inside the callback so CSS loads only when used.

### Assets
`wp_register_script( $h, $url, $deps, $ver, array( 'strategy' => 'defer', 'in_footer' => true ) )` (WP 6.3+ args array). For ES modules use the Script Modules API (`wp_register_script_module`, WP 6.5+). Version with the plugin version constant; use `.min` only when you really ship minified files.

## 4. Admin UX

- Put settings under **Settings** unless the plugin is a primary workflow; add a "Settings" link on the Plugins screen (done in the scaffold).
- Use core markup/classes (`wrap`, `notice`, `form-table`, `button-primary`) so RTL flipping and admin color schemes work.
- Admin notices: dismissible, shown only to users with the capability, translatable, never nag.
- Capability for menu pages: `manage_options` (site settings) or a custom capability mapped on activation.
- Screen-specific enqueues with `$hook_suffix` check.
- Show Persian-friendly inputs: `dir="auto"` on free-text inputs so Persian/English typing align naturally.

## 5. WooCommerce notes (if requested)

Check `class_exists( 'WooCommerce' )` after `plugins_loaded`; declare HPOS compatibility on `before_woocommerce_init`:
```php
add_action( 'before_woocommerce_init', function () {
	if ( class_exists( '\Automattic\WooCommerce\Utilities\FeaturesUtil' ) ) {
		\Automattic\WooCommerce\Utilities\FeaturesUtil::declare_compatibility( 'custom_order_tables', __FILE__, true );
	}
} );
```
Use `wc_get_order()` / order CRUD methods, not direct post/postmeta queries on orders. Payment gateways: extend `WC_Payment_Gateway` and read the PSP's official documentation for endpoints (do not guess Iranian gateway APIs). Toman vs Rial: confirm the store currency setting and never silently multiply by 10. Persian prices: convert digits only on output.

## 6. Multisite

Use `is_multisite()` branches only when needed; activation for network (`$network_wide`) loops `get_sites()`; uninstall loops sites; options via `get_site_option` for network-wide values.
