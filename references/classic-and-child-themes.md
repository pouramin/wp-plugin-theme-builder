# Classic themes and child themes

Use when the user needs PHP templates, the Customizer, a hybrid theme, or a child theme of an existing theme (check whether the parent is a block theme: if it has `theme.json` and `templates/*.html`, child themes also use block templates).

## Classic theme skeleton

```
slug/
  style.css          theme header (Theme Name, Text Domain, Requires..., Tags: rtl-language-support)
  functions.php      setup, enqueue, widgets/menus
  index.php header.php footer.php sidebar.php single.php page.php archive.php search.php 404.php comments.php
  template-parts/    content.php content-none.php ...
  inc/               customizer.php, template-tags.php
  assets/            css js fonts images
  rtl.css            only if you cannot use logical properties
  languages/         fa_IR.po/.mo, slug.pot
  screenshot.png
```

`functions.php` essentials:
```php
add_action( 'after_setup_theme', function () {
	load_theme_textdomain( 'slug', get_template_directory() . '/languages' );
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'html5', array( 'search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'style', 'script' ) );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'align-wide' );
	add_theme_support( 'wp-block-styles' );
	add_theme_support( 'editor-styles' );
	add_editor_style( 'assets/css/editor.css' );
	register_nav_menus( array( 'primary' => __( 'Primary menu', 'slug' ) ) );
} );
add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'slug-style', get_stylesheet_uri(), array(), wp_get_theme()->get( 'Version' ) );
	wp_style_add_data( 'slug-style', 'rtl', 'replace' ); // uses style-rtl.css only if you ship one
} );
```
Template rules: `<html <?php language_attributes(); ?>>`, `<body <?php body_class(); ?>>`, `wp_head()`, `wp_body_open()`, `wp_footer()`, `get_template_part()`, `the_posts_pagination()`, `esc_url( home_url( '/' ) )`, `the_title()` inside `esc_html` where printing manually, `get_the_permalink()` with `esc_url`. A classic theme can also ship a `theme.json` to get global styles and the editor palette (hybrid).

RTL: write logical CSS; if you cannot, supply `rtl.css` (auto-loaded for RTL locales per the Theme Handbook) containing only overrides (`direction: rtl;` plus flipped properties).

## Child theme

```
parent-child/
  style.css      /* Theme Name: X Child ... Template: parent-folder-name  Text Domain: x-child */
  functions.php
  languages/     only strings the child adds
```
`Template:` must equal the parent's **folder name**. Enqueue the parent stylesheet explicitly (do not use `@import`):
```php
add_action( 'wp_enqueue_scripts', function () {
	$parent = wp_get_theme( get_template() );
	wp_enqueue_style( 'parent-style', get_template_directory_uri() . '/style.css', array(), $parent->get( 'Version' ) );
	wp_enqueue_style( 'child-style', get_stylesheet_uri(), array( 'parent-style' ), wp_get_theme()->get( 'Version' ) );
} );
```
Override a template by copying it with the same relative path; override functions only if the parent wraps them in `if ( ! function_exists() )`; otherwise use hooks/filters. For Persian: add `load_child_theme_textdomain( 'x-child', get_stylesheet_directory() . '/languages' )`, add `fa_IR` strings for parent text domains with a filter on `gettext` only as a last resort (prefer shipping the parent's own translation file).

Parent update safety: never edit the parent; keep child changes minimal and documented.
