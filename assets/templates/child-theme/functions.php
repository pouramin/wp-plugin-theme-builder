<?php
/**
 * Child theme setup. Override a parent template by copying that file here (same relative path), and
 * override a parent function by defining it first when the parent wraps it in `if ( ! function_exists() )`.
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( '__PREFIX___setup' ) ) {
	/**
	 * Load this child theme's own translations (languages/fa_IR.mo for Persian).
	 *
	 * @return void
	 */
	function __PREFIX___setup() {
		load_child_theme_textdomain( '__SLUG__', get_stylesheet_directory() . '/languages' );
	}
}
add_action( 'after_setup_theme', '__PREFIX___setup' );

if ( ! function_exists( '__PREFIX___enqueue' ) ) {
	/**
	 * Parent stylesheet first, then ours, so our rules win without !important.
	 *
	 * Themes made with this skill already enqueue their own stylesheet under the handle "<slug>-style" (priority 10),
	 * so we depend on it. For any other parent we enqueue the parent's style.css ourselves.
	 *
	 * @return void
	 */
	function __PREFIX___enqueue() {
		$deps = array();

		if ( wp_get_theme()->parent() ) {
			if ( wp_style_is( '__PARENT__-style', 'enqueued' ) ) {
				$deps[] = '__PARENT__-style';
			} else {
				wp_enqueue_style( '__PARENT__-parent-style', get_template_directory_uri() . '/style.css', array(), wp_get_theme( get_template() )->get( 'Version' ) );
				$deps[] = '__PARENT__-parent-style';
			}
		}

		wp_enqueue_style( '__SLUG__-style', get_stylesheet_uri(), $deps, wp_get_theme()->get( 'Version' ) );
	}
}
add_action( 'wp_enqueue_scripts', '__PREFIX___enqueue', 20 );
