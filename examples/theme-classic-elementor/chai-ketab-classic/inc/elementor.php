<?php
/**
 * Elementor integration. Every function here is a harmless no-op when Elementor is not installed, so the
 * theme works the same with Elementor free, Elementor Pro, another builder, or none.
 *
 * With Elementor Pro, the Theme Builder can replace the header, footer, single, archive and 404 layouts.
 * Templates call chai_ketab_classic_do_location(); when it returns false they print the theme's own markup.
 * Elementor's "Canvas" and "Full Width" page templates need no support code from the theme.
 *
 * @package ChaiKetabClassic
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'chai_ketab_classic_do_location' ) ) {
	/**
	 * Print an Elementor Theme Builder location (header, footer, single, archive).
	 *
	 * @param string $location Location name.
	 * @return bool True when Elementor printed the location, so the caller must skip its own markup.
	 */
	function chai_ketab_classic_do_location( $location ) {
		return function_exists( 'elementor_theme_do_location' ) && elementor_theme_do_location( $location );
	}
}

if ( ! function_exists( 'chai_ketab_classic_register_elementor_locations' ) ) {
	/**
	 * Tell Elementor Pro which locations this theme supports.
	 *
	 * @param object $manager Elementor's theme locations manager.
	 * @return void
	 */
	function chai_ketab_classic_register_elementor_locations( $manager ) {
		$manager->register_all_core_location();
	}
}
add_action( 'elementor/theme/register_locations', 'chai_ketab_classic_register_elementor_locations' );
