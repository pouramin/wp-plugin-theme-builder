<?php
/**
 * Child theme setup. Override a parent template by copying that file here (same relative path), and
 * override a parent function by defining it first when the parent wraps it in `if ( ! function_exists() )`.
 *
 * @package ChaiKetabClassicChild
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'chai_ketab_classic_child_setup' ) ) {
	/**
	 * Load this child theme's own translations (languages/fa_IR.mo for Persian).
	 *
	 * @return void
	 */
	function chai_ketab_classic_child_setup() {
		load_child_theme_textdomain( 'chai-ketab-classic-child', get_stylesheet_directory() . '/languages' );
	}
}
add_action( 'after_setup_theme', 'chai_ketab_classic_child_setup' );

if ( ! function_exists( 'chai_ketab_classic_child_enqueue' ) ) {
	/**
	 * Parent stylesheet first, then ours, so our rules win without !important.
	 *
	 * Themes made with this skill already enqueue their own stylesheet under the handle "<slug>-style" (priority 10),
	 * so we depend on it. For any other parent we enqueue the parent's style.css ourselves.
	 *
	 * @return void
	 */
	function chai_ketab_classic_child_enqueue() {
		$deps = array();

		if ( wp_get_theme()->parent() ) {
			if ( wp_style_is( 'chai-ketab-classic-style', 'enqueued' ) ) {
				$deps[] = 'chai-ketab-classic-style';
			} else {
				wp_enqueue_style( 'chai-ketab-classic-parent-style', get_template_directory_uri() . '/style.css', array(), wp_get_theme( get_template() )->get( 'Version' ) );
				$deps[] = 'chai-ketab-classic-parent-style';
			}
		}

		wp_enqueue_style( 'chai-ketab-classic-child-style', get_stylesheet_uri(), $deps, wp_get_theme()->get( 'Version' ) );
	}
}
add_action( 'wp_enqueue_scripts', 'chai_ketab_classic_child_enqueue', 20 );
