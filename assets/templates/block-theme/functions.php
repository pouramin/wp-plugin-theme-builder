<?php
/**
 * Theme setup. Design belongs in theme.json; PHP only wires translations and assets.
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( '__PREFIX___setup' ) ) {
	/**
	 * Load bundled translations (languages/fa_IR.mo for Persian).
	 *
	 * @return void
	 */
	function __PREFIX___setup() {
		load_theme_textdomain( '__SLUG__', get_template_directory() . '/languages' );
	}
}
add_action( 'after_setup_theme', '__PREFIX___setup' );

if ( ! function_exists( '__PREFIX___enqueue' ) ) {
	/**
	 * Enqueue style.css (block themes do not load it automatically).
	 *
	 * @return void
	 */
	function __PREFIX___enqueue() {
		// get_template_directory_uri(), not get_stylesheet_uri(): with a child theme active the latter is the child's file.
		wp_enqueue_style(
			'__SLUG__-style',
			get_template_directory_uri() . '/style.css',
			array(),
			wp_get_theme( get_template() )->get( 'Version' )
		);
	}
}
add_action( 'wp_enqueue_scripts', '__PREFIX___enqueue' );
