<?php
/**
 * The Testimonial custom post type.
 *
 * @package Fatm
 */

namespace Fatm;

defined( 'ABSPATH' ) || exit;

/**
 * Registers the `fatm_testimonial` post type and its meta.
 */
class Post_Type {

	const POST_TYPE = 'fatm_testimonial';
	const META_NAME = '_fatm_customer';
	const META_STAR = '_fatm_rating';

	/**
	 * Register hooks.
	 *
	 * @return void
	 */
	public function hooks() {
		add_action( 'init', array( $this, 'register' ) );
	}

	/**
	 * Register the post type and its meta. All labels are translatable.
	 *
	 * @return void
	 */
	public function register() {
		register_post_type(
			self::POST_TYPE,
			array(
				'labels'       => array(
					'name'               => _x( 'Testimonials', 'post type general name', 'fa-testimonials' ),
					'singular_name'      => _x( 'Testimonial', 'post type singular name', 'fa-testimonials' ),
					'add_new'            => _x( 'Add New', 'testimonial', 'fa-testimonials' ),
					'add_new_item'       => __( 'Add new testimonial', 'fa-testimonials' ),
					'edit_item'          => __( 'Edit testimonial', 'fa-testimonials' ),
					'new_item'           => __( 'New testimonial', 'fa-testimonials' ),
					'view_item'          => __( 'View testimonial', 'fa-testimonials' ),
					'search_items'       => __( 'Search testimonials', 'fa-testimonials' ),
					'not_found'          => __( 'No testimonials found.', 'fa-testimonials' ),
					'not_found_in_trash' => __( 'No testimonials found in Trash.', 'fa-testimonials' ),
					'all_items'          => __( 'All testimonials', 'fa-testimonials' ),
					'menu_name'          => _x( 'Testimonials', 'admin menu', 'fa-testimonials' ),
				),
				'public'       => true,
				'show_in_rest' => true,
				'menu_icon'    => 'dashicons-format-quote',
				'supports'     => array( 'title', 'editor', 'thumbnail' ),
				'has_archive'  => false,
				'rewrite'      => array( 'slug' => 'testimonial' ),
			)
		);

		register_post_meta(
			self::POST_TYPE,
			self::META_NAME,
			array(
				'type'              => 'string',
				'single'            => true,
				'show_in_rest'      => true,
				'sanitize_callback' => 'sanitize_text_field',
				'auth_callback'     => array( $this, 'can_edit_meta' ),
			)
		);

		register_post_meta(
			self::POST_TYPE,
			self::META_STAR,
			array(
				'type'              => 'integer',
				'single'            => true,
				'show_in_rest'      => true,
				'sanitize_callback' => array( __CLASS__, 'sanitize_rating' ),
				'auth_callback'     => array( $this, 'can_edit_meta' ),
			)
		);
	}

	/**
	 * Only people who can edit testimonials may write the meta through REST.
	 *
	 * @return bool
	 */
	public function can_edit_meta() {
		return current_user_can( 'edit_posts' );
	}

	/**
	 * Clamp a rating to 1-5. Accepts Persian digits typed by editors.
	 *
	 * @param mixed $value Raw rating.
	 * @return int
	 */
	public static function sanitize_rating( $value ) {
		$value = absint( Format::to_latin_digits( is_scalar( $value ) ? $value : 0 ) );
		return max( 1, min( 5, $value ) );
	}
}
