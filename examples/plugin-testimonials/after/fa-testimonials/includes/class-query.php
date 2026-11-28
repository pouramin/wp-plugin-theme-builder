<?php
/**
 * Shared data access for the shortcode and the REST endpoint.
 *
 * @package Fatm
 */

namespace Fatm;

defined( 'ABSPATH' ) || exit;

/**
 * Reads published testimonials.
 */
class Query {

	/**
	 * Fetch published testimonials, newest first.
	 *
	 * @param int $count      How many (1-50).
	 * @param int $min_rating Lowest rating to include (1-5).
	 * @return array[] Each: id, title, content, customer, rating, timestamp.
	 */
	public static function get( $count = 5, $min_rating = 1 ) {
		$count      = max( 1, min( 50, (int) $count ) );
		$min_rating = max( 1, min( 5, (int) $min_rating ) );

		$posts = get_posts(
			array(
				'post_type'        => Post_Type::POST_TYPE,
				'post_status'      => 'publish',
				'posts_per_page'   => $count,
				'orderby'          => 'date',
				'order'            => 'DESC',
				'no_found_rows'    => true,
				'suppress_filters' => false,
				'meta_query'       => array( // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_query -- bounded by posts_per_page.
					array(
						'key'     => Post_Type::META_STAR,
						'value'   => $min_rating,
						'compare' => '>=',
						'type'    => 'NUMERIC',
					),
				),
			)
		);

		$items = array();
		foreach ( $posts as $post ) {
			$items[] = array(
				'id'        => (int) $post->ID,
				'title'     => get_the_title( $post ),
				'content'   => wp_strip_all_tags( apply_filters( 'the_content', $post->post_content ) ), // phpcs:ignore WordPress.NamingConventions.PrefixAllGlobals.NonPrefixedHooknameFound -- core filter.
				'customer'  => (string) get_post_meta( $post->ID, Post_Type::META_NAME, true ),
				'rating'    => (int) get_post_meta( $post->ID, Post_Type::META_STAR, true ),
				'timestamp' => (int) get_post_timestamp( $post ),
			);
		}
		return $items;
	}
}
