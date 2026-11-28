<?php
/**
 * Public read-only REST endpoint.
 *
 * @package Fatm
 */

namespace Fatm;

defined( 'ABSPATH' ) || exit;

/**
 * GET /wp-json/fa-testimonials/v1/testimonials
 */
class Rest_Api {

	const NAMESPACE_ID = 'fa-testimonials/v1';

	/**
	 * Register hooks.
	 *
	 * @return void
	 */
	public function hooks() {
		add_action( 'rest_api_init', array( $this, 'register_routes' ) );
	}

	/**
	 * Register the route. Published testimonials are public data, so the permission
	 * callback is explicitly open; the endpoint never exposes drafts.
	 *
	 * @return void
	 */
	public function register_routes() {
		register_rest_route(
			self::NAMESPACE_ID,
			'/testimonials',
			array(
				'methods'             => \WP_REST_Server::READABLE,
				'callback'            => array( $this, 'get_items' ),
				'permission_callback' => '__return_true',
				'args'                => array(
					'count'      => array(
						'type'              => 'integer',
						'default'           => 10,
						'minimum'           => 1,
						'maximum'           => 50,
						'sanitize_callback' => 'absint',
					),
					'min_rating' => array(
						'type'              => 'integer',
						'default'           => 1,
						'minimum'           => 1,
						'maximum'           => 5,
						'sanitize_callback' => 'absint',
					),
				),
			)
		);
	}

	/**
	 * Build the response.
	 *
	 * @param \WP_REST_Request $request Request.
	 * @return \WP_REST_Response
	 */
	public function get_items( $request ) {
		$out = array();
		foreach ( Query::get( $request['count'], $request['min_rating'] ) as $item ) {
			$out[] = array(
				'id'       => $item['id'],
				'title'    => $item['title'],
				'content'  => $item['content'],
				'customer' => $item['customer'],
				'rating'   => $item['rating'],
				'date'     => gmdate( 'c', $item['timestamp'] ),
			);
		}
		return rest_ensure_response( $out );
	}
}
