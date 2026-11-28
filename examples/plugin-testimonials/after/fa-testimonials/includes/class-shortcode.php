<?php
/**
 * The [testimonials] shortcode.
 *
 * @package Fatm
 */

namespace Fatm;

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
		add_shortcode( 'testimonials', array( $this, 'render' ) );
	}

	/**
	 * Register (not enqueue) front-end assets.
	 *
	 * @return void
	 */
	public function register_assets() {
		wp_register_style( 'fa-testimonials-frontend', FATM_URL . 'assets/css/frontend.css', array(), FATM_VERSION );
	}

	/**
	 * Render the shortcode. All output is escaped late.
	 *
	 * @param array|string $atts Shortcode attributes.
	 * @return string
	 */
	public function render( $atts ) {
		$atts = shortcode_atts(
			array(
				'count'      => 5,
				'min_rating' => 1,
			),
			$atts,
			'testimonials'
		);

		$options = Settings_Page::get_options();
		$items   = Query::get(
			absint( Format::to_latin_digits( $atts['count'] ) ),
			absint( Format::to_latin_digits( $atts['min_rating'] ) )
		);

		if ( ! $items ) {
			return '<p class="fa-testimonials-empty">' . esc_html__( 'No testimonials yet.', 'fa-testimonials' ) . '</p>';
		}

		wp_enqueue_style( 'fa-testimonials-frontend' );

		$html = '<div class="fa-testimonials fa-testimonials--' . esc_attr( $options['layout'] ) . '">';
		foreach ( $items as $item ) {
			$stars_label = sprintf(
				/* translators: %s: rating from 1 to 5 */
				__( 'Rated %s out of 5', 'fa-testimonials' ),
				Format::number( $item['rating'], $options )
			);

			$html .= '<blockquote class="fa-testimonials__item">';
			$html .= '<p class="fa-testimonials__stars" role="img" aria-label="' . esc_attr( $stars_label ) . '">' . esc_html( Format::stars( $item['rating'] ) ) . '</p>';
			$html .= '<p class="fa-testimonials__text">' . esc_html( $item['content'] ) . '</p>';
			$html .= '<footer class="fa-testimonials__meta">';
			if ( '' !== $item['customer'] ) {
				$html .= '<cite dir="auto">' . esc_html( $item['customer'] ) . '</cite> ';
			}
			$html .= '<time datetime="' . esc_attr( gmdate( 'c', $item['timestamp'] ) ) . '">' . esc_html( Format::date( $item['timestamp'], $options ) ) . '</time>';
			$html .= '</footer></blockquote>';
		}
		$html .= '</div>';

		return $html;
	}
}
