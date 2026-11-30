# Translation, Persian and RTL

Contents: 1 Model · 2 Writing translatable code · 3 Translating into Persian · 4 RTL layout · 5 Fonts & typography · 6 Digits, dates, text normalization · 7 Multilingual *content* · 8 Testing

## 1. The model

- **Source language is English**, text domain = plugin/theme slug (the folder name), shipped files live in `languages/`.
- Persian locale is **`fa_IR`**. File names WordPress looks for:
  - plugin: `languages/<slug>-fa_IR.mo` (loaded by `load_plugin_textdomain`)
  - theme: `languages/fa_IR.mo` (loaded by `load_theme_textdomain`)
- Load on the right hook, and do not call `__()` before `init` (WordPress 6.7+ emits a "translation loaded too early" notice and the string is not translated):
  - plugin: `add_action( 'init', fn() => load_plugin_textdomain( 'slug', false, dirname( plugin_basename( FILE ) ) . '/languages' ) );`
  - theme: `add_action( 'after_setup_theme', ... load_theme_textdomain( 'slug', get_template_directory() . '/languages' ) )`
  - Do not translate in class constants, property initialisers or top-level code; translate inside methods that run after `init`.
- Plugins/themes on wordpress.org get community translations from translate.wordpress.org; bundling `fa_IR` still helps private distribution and works offline.
- `.mo` is what runs; `.po` is the editable source; `.pot` is the template. `scripts/i18n_tool.py` produces all three.

## 2. Writing translatable code

| Need | Use |
|---|---|
| Return a string | `__( 'Text', 'slug' )` |
| Echo, in HTML text | `esc_html_e( 'Text', 'slug' )` / `echo esc_html__()` |
| Echo, in an attribute | `esc_attr__()` / `esc_attr_e()` |
| Same English word, different meaning | `_x( 'Post', 'noun: blog post', 'slug' )` |
| Count-dependent | `sprintf( _n( '%s item', '%s items', $n, 'slug' ), number_format_i18n( $n ) )` |
| Contains variables | `sprintf( /* translators: 1: user name, 2: count */ __( '%1$s has %2$d items', 'slug' ), $name, $n )` |
| JavaScript | `import { __, sprintf } from '@wordpress/i18n';` + `wp_set_script_translations( $handle, 'slug', $path )` |

Rules, each for a reason:
- The domain argument must be a **literal string**. Extraction tools (and `wp i18n make-pot`) read source text; a variable domain silently drops the string.
- **Never build sentences by concatenation** (`__('Hello') . $name . __('you have')`). Persian word order differs from English; the translator must see and reorder whole sentences. Use numbered placeholders.
- Keep HTML out of strings where possible; if a link is needed: `sprintf( __( 'Read the <a href="%s">guide</a>', 'slug' ), esc_url( $url ) )` then `wp_kses_post()` on output.
- Do not translate: option names, hook names, CSS classes, post-type keys, capability names, array keys, URLs, code identifiers.
- Admin menu slugs and shortcode tags stay ASCII and stable across languages.
- Custom post types / taxonomies: translate `labels`, keep `rewrite.slug` ASCII by default; expose a setting if the user wants Persian permalinks.
- theme.json names (colors, font sizes, template parts) are translated through the theme's text domain with contexts such as `Color name`; `i18n_tool.py` extracts them. Verify the list against `wp-includes/theme-i18n.json` of the target WordPress version if you have the source.
- Plugin/theme header fields (`Plugin Name`, `Description`, `Theme Name`) are translatable too; the tool adds them to the `.pot`.

## 3. Translating into Persian

Do the translation yourself, in the `.po`, after `i18n_tool.py all`. Aim for how a Persian WordPress admin would phrase it, not a word-for-word rendering.

- **Tone**: formal-neutral, polite imperative («ذخیره کنید», not «ذخیره کن»); consistent «شما».
- **Orthography**: Persian **ی** (U+06CC) and **ک** (U+06A9), never Arabic ي/ك (the checker warns). Use **half-space / ZWNJ (U+200C)** in: می‌شود, نمی‌تواند, کتاب‌ها, خوش‌آمدگویی, تنظیم‌ها, بزرگ‌تر, ایمیل‌ها. Do not use a normal space where a half-space belongs.
- **Punctuation**: «guillemets», Persian comma `،`, semicolon `؛`, question mark `؟`. Keep `...`/`…` consistent with the English.
- **Placeholders are untouchable**: `%s`, `%1$s`, `%d`, `{name}`, HTML tags and entities must appear exactly as in English (order may change only when numbered). The checker verifies this.
- **Latin brand and technical names stay Latin** inside Persian sentences: WordPress, Elementor, WooCommerce, URL, API, SEO. Do not transliterate them.
- **Plural**: Persian does not inflect for number; fill both `msgstr[0]` and `msgstr[1]` with the same natural phrasing (e.g. «%s مورد»).
- **Match WordPress's own Persian admin vocabulary** so users see familiar words: Dashboard پیشخوان, Posts نوشته‌ها, Pages برگه‌ها, Media رسانه, Comments دیدگاه‌ها, Appearance نمایش, Themes پوسته‌ها, Plugins افزونه‌ها, Users کاربران, Tools ابزارها, Settings تنظیمات, Categories دسته‌ها, Tags برچسب‌ها, Widgets ابزارک‌ها, Save Changes ذخیره تغییرات. When unsure, check translate.wordpress.org (fa) for the term.
- Keep terminology consistent across the project by adding choices to `assets/fa-glossary.json`.
- UI space is tight: Persian is often shorter than German but longer than English for verbs; check buttons do not wrap awkwardly.

## 4. RTL layout

How WordPress signals RTL: `is_rtl()`, `<html dir="rtl">` via `language_attributes()`, `body.rtl`, and the `rtl` admin color/CSS pipeline.

**Preferred: logical CSS, no RTL file needed.**

| Physical (avoid) | Logical (use) |
|---|---|
| `margin-left/right` | `margin-inline-start/end` |
| `padding-left/right` | `padding-inline-start/end` (or `padding-inline: a b`) |
| `border-left` | `border-inline-start` |
| `left: 0` / `right: 0` | `inset-inline-start: 0` / `inset-inline-end: 0` |
| `text-align: left/right` | `text-align: start/end` |
| `float: left` | `float: inline-start` (or flex/grid) |
| `border-top-left-radius` | `border-start-start-radius` |

Things logical properties do **not** fix:
- Directional icons (arrows, chevrons, "back/next"): mirror in RTL: `[dir="rtl"] .icon-arrow { transform: scaleX(-1); }` (or `:dir(rtl)`).
- `transform: translateX()`, `background-position: left`, gradient directions, box-shadow x-offsets, CSS animations that slide sideways.
- Carousels/sliders (set the library's `rtl`/`dir` option from `is_rtl()`), range inputs, progress bars, charts, scroll position code (`scrollLeft` is negative or reversed depending on browser; prefer `scrollTo({ left, behavior })` and test).
- Numbers, phone numbers, URLs, emails, code inside Persian text: wrap in `<bdi>` or `unicode-bidi: isolate; direction: ltr;` so they do not jumble.
- User-generated mixed-direction text: `unicode-bidi: plaintext;` or `dir="auto"`.

When you must write physical CSS (third-party code, complex sliders): ship `*-rtl.css` and register with
`wp_style_add_data( $handle, 'rtl', 'replace' );` (core loads `file-rtl.css` instead of `file.css` on RTL sites). A classic theme's `rtl.css` in the theme root is loaded automatically on RTL locales (Theme Handbook). For Gutenberg blocks built with `@wordpress/scripts`, RTL stylesheets are generated automatically.

Admin screens: use core's classes (`wrap`, `form-table`, `widefat`) and WordPress flips them for you; custom admin CSS follows the same logical rules.

## 5. Fonts & typography

- Default Persian web font: **Vazirmatn** (SIL OFL; free to bundle). Fetch via `npm pack vazirmatn` and use `package/fonts/webfonts/Vazirmatn[wght].woff2` (variable font; `scaffold.py block-theme` and `classic-theme` do this). Ship `OFL.txt`. Alternative libre fonts: Sahel, Shabnam, Samim, Estedad (check each license). Commercial Persian themes mostly ship another self-hosted family (YekanBakh, IranYekan and Peyda turned up in a small marketplace study); a client may ask for one. Check its licence before bundling; Vazirmatn is the licence-safe default.
- **Bundle locally**; do not hotlink Google Fonts or CDNs (privacy rules, wordpress.org guidelines, reliability on filtered networks).
- Block theme: `theme.json` → `settings.typography.fontFamilies[].fontFace[].src: ["file:./assets/fonts/Vazirmatn-VF.woff2"]` with `fontWeight: "100 900"`, `fontDisplay: swap`.
- Classic/plugin CSS: `@font-face { font-family: Vazirmatn; src: url(../fonts/Vazirmatn-VF.woff2) format('woff2'); font-weight: 100 900; font-display: swap; }`.
- Stack: `Vazirmatn, Tahoma, "Segoe UI", system-ui, sans-serif`. Apply the Persian stack under `:lang(fa)` / `body.rtl` so English pages keep their own font.
- **Never use `letter-spacing`** on Persian/Arabic-script text: it breaks letter joining. Avoid `text-transform` (no case in Persian), `font-style: italic` (synthetic slant looks poor), and justified text without testing.
- Line height 1.7-1.9 and slightly larger base size (about 1.0625rem) read better than Latin defaults.

## 6. Digits, dates, text normalization

```php
// Persian digits for display
function myp_to_fa_digits( $s ) {
	return strtr( (string) $s, array( '0' => '۰', '1' => '۱', '2' => '۲', '3' => '۳', '4' => '۴', '5' => '۵', '6' => '۶', '7' => '۷', '8' => '۸', '9' => '۹' ) );
}
// Latin digits for storage/validation - users type Persian or Arabic-Indic digits into phone/price/number fields
function myp_to_latin_digits( $s ) {
	return strtr( (string) $s, array(
		'۰' => '0', '۱' => '1', '۲' => '2', '۳' => '3', '۴' => '4', '۵' => '5', '۶' => '6', '۷' => '7', '۸' => '8', '۹' => '9',
		'٠' => '0', '١' => '1', '٢' => '2', '٣' => '3', '٤' => '4', '٥' => '5', '٦' => '6', '٧' => '7', '٨' => '8', '٩' => '9',
		'٫' => '.', '٬' => ',',
	) );
}
// Normalise Arabic look-alikes before saving/searching/comparing Persian text
function myp_normalize_fa( $s ) {
	return strtr( (string) $s, array( 'ي' => 'ی', 'ى' => 'ی', 'ك' => 'ک', 'ـ' => '' ) );
}
```
- **Always convert incoming numeric input with `myp_to_latin_digits()` before `absint()`/`floatval()`/regex**, otherwise Persian digits silently become 0.
- Offer digit style as a setting (Latin / Persian) and apply it on output only; default to the site's convention.

**Persian digits by font instead of by PHP (themes): `scaffold.py <theme> --digits fa`.** Vazirmatn ships an official *Farsi-Digits* build ("Vazirmatn FD", 9 static weights, OFL; checked in the `vazirmatn` npm package) that draws Latin `0-9` as `۰-۹`. Several Persian marketplace themes use the same idea under the name "FaNum". It is the right tool for *theme* text (prices, dates, counters, anything you did not write the PHP for), because the underlying text stays Latin: copy, search, `absint()`, screen readers and `<input type="number">` are unaffected.
- **It changes every digit in the text it styles**, including a phone number, order code or year inside an English sentence (verified by rendering: "Order 4815" becomes "Order ۴۸۱۵"). The scaffold therefore applies it only on Persian pages (`html:lang(fa)`), so English pages keep Latin digits, and provides `.digits-latin` (`<span class="digits-latin">0912...</span>`) for anything that must stay Latin on a Persian page.
- It bundles both fonts: the variable font for non-Persian pages and static FD weights (default 400, 500, 700; `--fd-weights`; about 48 KB each) for Persian pages.
- Use the PHP converter above instead when a *plugin* prints the number, when only some numbers should be Persian, or when output goes to a context without your CSS (emails, REST, PDFs).
- Use `number_format_i18n()` for separators; it follows the locale file.
- Use the `mb_*` string functions for Persian text, never `strlen`/`substr`.

**Jalali (Shamsi) calendar**: WordPress dates are Gregorian. For Jalali display use PHP's `intl` when available (check `class_exists( 'IntlDateFormatter' )`):

```php
// ICU rejects bare UTC offsets. wp_timezone_string() returns '+00:00' on every site that never picked
// a city (the WordPress default), and `new IntlDateFormatter( ..., '+00:00', ... )` then throws.
function myp_icu_timezone() {
	$tz = wp_timezone_string(); // 'Asia/Tehran', or an offset like '+03:30'.
	return preg_match( '/^[+-]\d{2}:\d{2}$/', $tz ) ? 'GMT' . $tz : $tz;
}
function myp_jalali_date( $timestamp, $pattern = 'd MMMM y', $latin_digits = false ) {
	if ( class_exists( 'IntlDateFormatter' ) ) {
		try {
			$locale = 'fa_IR@calendar=persian' . ( $latin_digits ? ';numbers=latn' : '' );
			$f      = new IntlDateFormatter( $locale, IntlDateFormatter::NONE, IntlDateFormatter::NONE, myp_icu_timezone(), IntlDateFormatter::TRADITIONAL, $pattern );
			$out    = $f ? $f->format( (int) $timestamp ) : false;
			if ( false !== $out ) {
				return $out;
			}
		} catch ( \Throwable $e ) {
			// fall through to Gregorian: a date must never take the page down.
		}
	}
	return wp_date( get_option( 'date_format' ), (int) $timestamp );
}
// myp_jalali_date( 2026-03-21 12:00 UTC, 'd MMMM y', true ) -> "1 فروردین 1405" ( "۱ فروردین ۱۴۰۵" with $latin_digits = false ).
// Run exactly as written in WordPress 7.1 / PHP 7.4 with intl, at the site timezones '+00:00' (the default),
// '+03:30' and 'Asia/Tehran': same output each time. The first version of this snippet fataled at '+00:00'.
```
- No `intl` on the host? Use the user's existing Jalali plugin (WP-Parsidate) or `morilog/jalali` through Composer (prefix its namespace). Do not hand-roll leap-year math.
- Store Gregorian/UTC in the database; convert only for display and for parsing user input.
- Use the timezone identifier (`Asia/Tehran`), never a fixed UTC offset; Iran's offset rules changed in recent years.
- Persian week starts on Saturday: `start_of_week` option = 6 (WordPress core already sets it for fa_IR).

## 7. Multilingual *content* (site in Persian and English)

UI translation (above) is separate from translated posts/pages. When the site itself is bilingual, integrate with the plugin the site uses; do not build your own language layer.
- **Polylang**: `pll_register_string( 'name', $string, 'Group' )` once, output with `pll__()`/`pll_e()`; `pll_current_language()`; `pll_get_post( $id, $lang )`. Register CPTs/taxonomies as translatable through the `pll_get_post_types` / `pll_get_taxonomies` filters.
- **WPML**: `wpml-config.xml` in the plugin root declares translatable options/CPTs/custom fields; `do_action( 'wpml_register_single_string', ... )` and `apply_filters( 'wpml_translate_single_string', ... )` for runtime strings.
- **TranslatePress / Weglot-type tools** translate rendered output; just keep strings in templates and escape properly.
- Always output `language_attributes()` in `<html>`; mark foreign snippets with `lang="en"` or `lang="fa"` so screen readers and fonts switch.
- Emails to users in their language: `switch_to_locale( $user_locale ); ... restore_previous_locale();` and use `get_user_locale()`/`determine_locale()`.
- Admins can use English admin on a Persian site: per-user language (Users → Profile) works automatically if text domains are loaded correctly.

## 8. Testing the Persian/RTL result

1. `python3 scripts/i18n_tool.py status <dir> --lang fa_IR` shows zero untranslated, `check_project.py` has no i18n errors.
2. Switch a test site to Persian: WP-CLI `wp language core install fa_IR && wp site switch-language fa_IR`, or Settings → General → Site Language. In WordPress Playground you can set the language in the Blueprint (`setSiteLanguage` step, if your Playground version has it).
3. Visual pass in RTL: header/nav order, icons, form alignment, breadcrumbs, pagination arrows, tables, modals, sliders, admin settings page, editor (Gutenberg) preview, Elementor editor panel.
4. Test mixed content: an English product name, a phone number, and a URL inside a Persian sentence.
5. Verify the theme/plugin still looks right in English (LTR); logical CSS makes both work, but confirm.
