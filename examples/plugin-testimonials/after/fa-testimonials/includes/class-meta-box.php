<?php
/**
 * Customer name + star rating meta box.
 *
 * @package Fatm
 */

namespace Fatm;

defined( 'ABSPATH' ) || exit;

/**
 * Meta box on the testimonial edit screen (nonce + capability checked on save).
 */
class Meta_Box {

	const NONCE_ACTION = 'fatm_save_meta';
	const NONCE_FIELD  = 'fatm_meta_nonce';

	/**
	 * Register hooks.
	 *
	 * @return void
	 */
	public function hooks() {
		add_action( 'add_meta_boxes', array( $this, 'add' ) );
		add_action( 'save_post_' . Post_Type::POST_TYPE, array( $this, 'save' ) );
	}

	/**
	 * Add the box.
	 *
	 * @return void
	 */
	public function add() {
		add_meta_box(
			'fatm_details',
			__( 'Testimonial details', 'fa-testimonials' ),
			array( $this, 'render' ),
			Post_Type::POST_TYPE,
			'side',
			'high'
		);
	}

	/**
	 * Print the fields.
	 *
	 * @param \WP_Post $post Current post.
	 * @return void
	 */
	public function render( $post ) {
		$name   = (string) get_post_meta( $post->ID, Post_Type::META_NAME, true );
		$rating = (int) get_post_meta( $post->ID, Post_Type::META_STAR, true );
		$rating = $rating ? $rating : 5;

		wp_nonce_field( self::NONCE_ACTION, self::NONCE_FIELD );
		?>
		<p>
			<label for="fatm_customer"><?php esc_html_e( 'Customer name', 'fa-testimonials' ); ?></label>
			<input type="text" id="fatm_customer" name="fatm_customer" class="widefat" dir="auto" value="<?php echo esc_attr( $name ); ?>" />
		</p>
		<p>
			<label for="fatm_rating"><?php esc_html_e( 'Rating', 'fa-testimonials' ); ?></label>
			<select id="fatm_rating" name="fatm_rating" class="widefat">
				<?php for ( $i = 5; $i >= 1; $i-- ) : ?>
					<option value="<?php echo esc_attr( (string) $i ); ?>" <?php selected( $rating, $i ); ?>>
						<?php echo esc_html( Format::stars( $i ) ); ?>
					</option>
				<?php endfor; ?>
			</select>
		</p>
		<?php
	}

	/**
	 * Save the fields.
	 *
	 * @param int $post_id Post ID.
	 * @return void
	 */
	public function save( $post_id ) {
		if ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) {
			return;
		}
		if ( ! isset( $_POST[ self::NONCE_FIELD ] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST[ self::NONCE_FIELD ] ) ), self::NONCE_ACTION ) ) {
			return;
		}
		if ( ! current_user_can( 'edit_post', $post_id ) ) {
			return;
		}

		if ( isset( $_POST['fatm_customer'] ) ) {
			update_post_meta( $post_id, Post_Type::META_NAME, sanitize_text_field( wp_unslash( $_POST['fatm_customer'] ) ) );
		}
		if ( isset( $_POST['fatm_rating'] ) ) {
			update_post_meta( $post_id, Post_Type::META_STAR, Post_Type::sanitize_rating( sanitize_text_field( wp_unslash( $_POST['fatm_rating'] ) ) ) );
		}
	}
}
