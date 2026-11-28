# Working with other plugins

Contents: 1 General policy · 2 Dependency pattern · 3 Per-plugin notes · 4 Persian ecosystem · 5 Bundling libraries

## 1. General policy

- Extend through the other plugin's **public hooks and documented APIs** only. Read its current developer docs first (names change between versions); if you cannot, leave a clearly marked adapter and tell the user.
- Detect, don't assume: the project must load, show a notice, and stay inert when the dependency is missing or too old.
- Never copy or bundle proprietary/premium code, never nulled releases. Free plugins you only *call* are not bundled.
- Declare compatibility honestly (`Requires Plugins`, minimum versions in the readme, tested-up-to values).

## 2. Dependency pattern

1. Header: `Requires Plugins: elementor, woocommerce` (WordPress 6.5+; slugs of wordpress.org-hosted plugins, comma-separated). WordPress then blocks activation and shows an install prompt. It does not replace code guards.
2. Runtime guard, after plugins are loaded:
```php
add_action( 'plugins_loaded', function () {
	if ( ! class_exists( 'WooCommerce' ) ) {
		add_action( 'admin_notices', 'myp_notice_missing_wc' );
		return;
	}
	myp_boot_wc_features();
}, 20 );
```
Prefer the dependency's own "loaded" action when it has one (`elementor/loaded`, `woocommerce_loaded`, `acf/init`, `pll_init`).
3. Min version check with `version_compare()` against the dependency's version constant.
4. Notices use translatable strings with numbered placeholders (see the Elementor scaffold) and `current_user_can( 'activate_plugins' )`.

## 3. Per-plugin notes

| Plugin | Integrate via | Gotchas |
|---|---|---|
| **Elementor** | `elementor/*` actions, `Widget_Base` (see `elementor-addons.md`) | Minimum version constant; Pro-only features need `ELEMENTOR_PRO_VERSION` |
| **WooCommerce** | hooks/filters (`woocommerce_*`), `WC_Payment_Gateway`, REST/Store API, template overrides in `yourplugin/woocommerce/` | Declare HPOS + Cart/Checkout blocks compatibility; use CRUD (`wc_get_order`, `WC_Product`); never read/write orders via post tables; currency Toman/Rial confusion |
| **ACF** | `get_field()`, `acf_add_local_field_group()` (code-defined fields), `acf/init` | Check `function_exists( 'get_field' )`; escape values by field type |
| **Contact Form 7 / Gravity Forms / WPForms** | their hooks (`wpcf7_*`, `gform_*`) | Don't re-implement forms unless asked; nonce/spam handling stays with them |
| **Yoast SEO / Rank Math** | their filters for metadata, schema, sitemaps | Persian slugs and titles: don't force Latin transliteration |
| **Polylang / WPML / TranslatePress** | see `i18n-persian-rtl.md` §7 | Register strings and translatable CPTs through their APIs |
| **WP-Parsidate (Jalali)** | `parsidate()` function if `function_exists( 'parsidate' )` | Skip your own Jalali conversion when it is active to avoid double-converting dates |
| **Gutenberg plugin** | not required; target core blocks | Test with and without |
| **WP-CLI / Action Scheduler** | `Action_Scheduler` for heavy queues (bundled with WooCommerce) | Use instead of long WP-Cron jobs when present |

## 4. Persian ecosystem

- Iranian payment gateways, SMS providers, shipping (Post, Tipax) and Jalali plugins each have their own current APIs and often differ per provider. Ask which provider and use their official docs; do **not** guess endpoints, parameters or callback formats. Wrap each provider behind a small adapter class so it is swappable, store credentials in options (masked), log without secrets, and handle the callback verification (amount, authority/token, replay).
- Prices: respect the store's currency (Toman vs Rial) and show Persian digits only at output. Convert user-entered Persian digits to Latin before any numeric handling.
- SMS: country code `+98`/leading-zero normalization for mobile numbers (`09xxxxxxxxx` ↔ `+989xxxxxxxxx`), convert digits first, validate with a regex such as `^(\+98|0)?9\d{9}$`.
- National ID (کد ملی) / postal code validators: implement from the published checksum rules, with tests; accept Persian digits.

## 5. Bundling libraries

Prefer WordPress core functions. If a Composer library is unavoidable: pin versions, include licenses, ship only `vendor` runtime files, and prefix namespaces with Strauss or PHP-Scoper so two plugins with different versions do not collide. Do not load libraries from CDNs.
