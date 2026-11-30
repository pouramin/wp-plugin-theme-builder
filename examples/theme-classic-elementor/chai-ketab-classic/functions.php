<?php
/**
 * Theme setup. Keep this file small: features live in templates and in inc/.
 *
 * @package ChaiKetabClassic
 */

defined( 'ABSPATH' ) || exit;

require_once get_template_directory() . '/inc/elementor.php';

if ( ! function_exists( 'chai_ketab_classic_setup' ) ) {
	/**
	 * Theme supports, menus and translations. Runs on after_setup_theme, the right hook for themes.
	 *
	 * @return void
	 */
	function chai_ketab_classic_setup() {
		// Bundled translations: languages/fa_IR.mo for Persian.
		load_theme_textdomain( 'chai-ketab-classic', get_template_directory() . '/languages' );

		add_theme_support( 'automatic-feed-links' );
		add_theme_support( 'title-tag' );
		add_theme_support( 'post-thumbnails' );
		add_theme_support( 'responsive-embeds' );
		add_theme_support( 'align-wide' );
		add_theme_support( 'wp-block-styles' );
		add_theme_support( 'custom-logo', array( 'height' => 80, 'width' => 240, 'flex-width' => true, 'flex-height' => true ) );
		add_theme_support(
			'html5',
			array( 'search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'style', 'script', 'navigation-widgets' )
		);

		register_nav_menus(
			array(
				'primary' => __( 'Primary menu', 'chai-ketab-classic' ),
				'footer'  => __( 'Footer menu', 'chai-ketab-classic' ),
			)
		);
	}
}
add_action( 'after_setup_theme', 'chai_ketab_classic_setup' );

if ( ! function_exists( 'chai_ketab_classic_content_width' ) ) {
	/**
	 * Default width for embeds, in px.
	 *
	 * @return void
	 */
	function chai_ketab_classic_content_width() {
		$GLOBALS['content_width'] = 720; // phpcs:ignore WordPress.WP.GlobalVariablesOverride.Prohibited -- documented WordPress global.
	}
}
add_action( 'after_setup_theme', 'chai_ketab_classic_content_width', 0 );

if ( ! function_exists( 'chai_ketab_classic_widgets' ) ) {
	/**
	 * One sidebar. The layout only reserves a column for it when it has widgets.
	 *
	 * @return void
	 */
	function chai_ketab_classic_widgets() {
		register_sidebar(
			array(
				'id'            => 'sidebar-1',
				'name'          => __( 'Sidebar', 'chai-ketab-classic' ),
				'description'   => __( 'Widgets added here appear next to your content.', 'chai-ketab-classic' ),
				'before_widget' => '<section id="%1$s" class="widget %2$s">',
				'after_widget'  => '</section>',
				'before_title'  => '<h2 class="widget-title">',
				'after_title'   => '</h2>',
			)
		);
	}
}
add_action( 'widgets_init', 'chai_ketab_classic_widgets' );

if ( ! function_exists( 'chai_ketab_classic_enqueue' ) ) {
	/**
	 * Styles and the threaded-comments script, loaded only where needed.
	 *
	 * @return void
	 */
	function chai_ketab_classic_enqueue() {
		// get_template_directory_uri(), not get_stylesheet_uri(): when a child theme is active the second one points
		// at the CHILD's style.css, which would load it before (and instead of) this theme's own stylesheet.
		wp_enqueue_style( 'chai-ketab-classic-style', get_template_directory_uri() . '/style.css', array(), wp_get_theme( get_template() )->get( 'Version' ) );

		if ( is_singular() && comments_open() && get_option( 'thread_comments' ) ) {
			wp_enqueue_script( 'comment-reply' );
		}
	}
}
add_action( 'wp_enqueue_scripts', 'chai_ketab_classic_enqueue' );

if ( ! function_exists( 'chai_ketab_classic_body_class' ) ) {
	/**
	 * Add `has-sidebar` when the sidebar has widgets, so CSS can give it a column.
	 *
	 * @param string[] $classes Body classes.
	 * @return string[]
	 */
	function chai_ketab_classic_body_class( $classes ) {
		if ( is_active_sidebar( 'sidebar-1' ) ) {
			$classes[] = 'has-sidebar';
		}
		return $classes;
	}
}
add_filter( 'body_class', 'chai_ketab_classic_body_class' );
