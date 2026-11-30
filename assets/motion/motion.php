<?php
/**
 * Motion effects: scroll reveal, image wipe, text reveal, counters, marquee, parallax, magnetic buttons, custom cursor,
 * typed text, optional preloader. Everything is off the page until a class from assets/motion/motion.css is used.
 *
 * Options (all off unless stated): add_filter( '__PREFIX___motion', fn ( $o ) => array_merge( $o, array( 'preloader' => true ) ) );
 *   enabled        (true)  load motion.css and motion.js at all
 *   preloader      (false) a thin bar and curtain; it never waits for the `load` event and lifts itself after 1.6 s
 *   cursor         (false) a follower ring on mouse pointers (never on touch)
 *   smooth_anchors (false) native smooth scrolling for in-page links (keyboard and wheel scrolling are untouched)
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( '__PREFIX___motion_options' ) ) {
	/**
	 * Motion options after the theme-level filter.
	 *
	 * @return array{enabled:bool,preloader:bool,cursor:bool,smooth_anchors:bool}
	 */
	function __PREFIX___motion_options() {
		$defaults = array(
			'enabled'        => true,
			'preloader'      => false,
			'cursor'         => false,
			'smooth_anchors' => false,
		);
		$options  = apply_filters( '__PREFIX___motion', $defaults );
		return array_merge( $defaults, is_array( $options ) ? $options : array() );
	}
}

if ( ! function_exists( '__PREFIX___motion_active' ) ) {
	/**
	 * Motion is for visitors: not the Customizer preview, not an Elementor editor or preview.
	 *
	 * @return bool
	 */
	function __PREFIX___motion_active() {
		$options = __PREFIX___motion_options();
		if ( ! $options['enabled'] || is_customize_preview() ) {
			return false;
		}
		// Elementor loads the page in a preview frame with ?elementor-preview=ID.
		// phpcs:ignore WordPress.Security.NonceVerification.Recommended -- read-only check of a query flag.
		if ( isset( $_GET['elementor-preview'] ) ) {
			return false;
		}
		return true;
	}
}

if ( ! function_exists( '__PREFIX___motion_head' ) ) {
	/**
	 * The one inline script: switch the hidden "before" states on, but only for visitors who have not asked for
	 * reduced motion. Without it (or without JavaScript) every element is simply visible.
	 *
	 * @return void
	 */
	function __PREFIX___motion_head() {
		if ( ! __PREFIX___motion_active() ) {
			return;
		}
		$options = __PREFIX___motion_options();
		$pre     = $options['preloader'] ? "r.classList.add('mo-preloading');" : '';
		$js      = "(function(d){var r=d.documentElement;if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){return;}r.classList.add('has-motion');" . $pre . '}(document));';
		wp_print_inline_script_tag( $js );
	}
}
add_action( 'wp_head', '__PREFIX___motion_head', 1 );

if ( ! function_exists( '__PREFIX___motion_assets' ) ) {
	/**
	 * Load the stylesheet in the head and the script deferred in the footer.
	 *
	 * @return void
	 */
	function __PREFIX___motion_assets() {
		if ( ! __PREFIX___motion_active() ) {
			return;
		}
		$dir = get_template_directory();
		$uri = get_template_directory_uri();
		$css = $dir . '/assets/motion/motion.css';
		$js  = $dir . '/assets/motion/motion.js';
		if ( ! is_readable( $css ) || ! is_readable( $js ) ) {
			return;
		}
		wp_enqueue_style( '__SLUG__-motion', $uri . '/assets/motion/motion.css', array(), (string) filemtime( $css ) );
		wp_enqueue_script(
			'__SLUG__-motion',
			$uri . '/assets/motion/motion.js',
			array(),
			(string) filemtime( $js ),
			array(
				'in_footer' => true,
				'strategy'  => 'defer',
			)
		);
	}
}
add_action( 'wp_enqueue_scripts', '__PREFIX___motion_assets' );

if ( ! function_exists( '__PREFIX___motion_body_class' ) ) {
	/**
	 * Body classes for the options that need one.
	 *
	 * @param string[] $classes Body classes.
	 * @return string[]
	 */
	function __PREFIX___motion_body_class( $classes ) {
		if ( ! __PREFIX___motion_active() ) {
			return $classes;
		}
		$options = __PREFIX___motion_options();
		if ( $options['cursor'] ) {
			$classes[] = 'mo-cursor-on';
		}
		if ( $options['smooth_anchors'] ) {
			$classes[] = 'mo-smooth-anchors';
		}
		return $classes;
	}
}
add_filter( 'body_class', '__PREFIX___motion_body_class' );

if ( ! function_exists( '__PREFIX___motion_preloader' ) ) {
	/**
	 * Preloader markup. Hidden by CSS unless html.mo-preloading is set, so it never covers a page without JavaScript.
	 *
	 * @return void
	 */
	function __PREFIX___motion_preloader() {
		if ( ! __PREFIX___motion_active() || ! __PREFIX___motion_options()['preloader'] ) {
			return;
		}
		echo '<div class="mo-preloader" aria-hidden="true"><span class="mo-preloader__bar"></span></div>';
	}
}
add_action( 'wp_body_open', '__PREFIX___motion_preloader', 1 );
