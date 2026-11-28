<?php
/**
 * Example front-end output: [__PREFIX__] shortcode.
 *
 * @package __NS__
 */

namespace __NS__;

defined( 'ABSPATH' ) || exit;

/**
 * Registers the shortcode and enqueues its CSS only when it is used.
 */
class Shortcode {

	/**
	 * Register hooks.
	 *
	 * @return void
	 */
	public function hooks() {
		add_action( 'wp_enqueue_scripts', array( $this, 'register_assets' ) );
		add_shortcode( '__PREFIX__', array( $this, 'render' ) );
	}

	/**
	 * Register (not enqueue) front-end assets.
	 *
	 * @return void
	 */
	public function register_assets() {
		wp_register_style( '__SLUG__-frontend', __CONST___URL . 'assets/css/frontend.css', array(), __CONST___VERSION );
	}

	/**
	 * Render the shortcode. All output is escaped late.
	 *
	 * @param array $atts Shortcode attributes.
	 * @return string
	 */
	public function render( $atts ) {
		$options = get_option( Settings_Page::OPTION, array() );
		if ( empty( $options['enabled'] ) ) {
			return '';
		}

		$atts = shortcode_atts(
			array( 'text' => '' ),
			$atts,
			'__PREFIX__'
		);

		$text = '' !== $atts['text'] ? $atts['text'] : ( isset( $options['greeting'] ) ? $options['greeting'] : '' );
		if ( '' === $text ) {
			$text = __( 'Hello, world!', '__SLUG__' );
		}

		wp_enqueue_style( '__SLUG__-frontend' );

		return '<p class="__SLUG__-greeting">' . esc_html( $text ) . '</p>';
	}
}
