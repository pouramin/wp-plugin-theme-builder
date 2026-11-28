<?php
/**
 * Theme setup. Design belongs in theme.json; PHP only wires translations and assets.
 *
 * @package ChaiKetab
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'chai_ketab_setup' ) ) {
	/**
	 * Load bundled translations (languages/fa_IR.mo for Persian).
	 *
	 * @return void
	 */
	function chai_ketab_setup() {
		load_theme_textdomain( 'chai-ketab', get_template_directory() . '/languages' );
	}
}
add_action( 'after_setup_theme', 'chai_ketab_setup' );

if ( ! function_exists( 'chai_ketab_enqueue' ) ) {
	/**
	 * Enqueue style.css (block themes do not load it automatically).
	 *
	 * @return void
	 */
	function chai_ketab_enqueue() {
		wp_enqueue_style(
			'chai-ketab-style',
			get_stylesheet_uri(),
			array(),
			wp_get_theme()->get( 'Version' )
		);
	}
}
add_action( 'wp_enqueue_scripts', 'chai_ketab_enqueue' );
