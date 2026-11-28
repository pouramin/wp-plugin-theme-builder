<?php
/**
 * Plugin Name:       FA Testimonials
 * Description:       Customer testimonials with star ratings, a shortcode, a REST endpoint and optional Jalali dates.
 * Version:           1.0.0
 * Requires at least: 6.5
 * Requires PHP:      7.4
 * Author:            pouramin
 * License:           GPL-2.0-or-later
 * Text Domain:       fa-testimonials
 * Domain Path:       /languages
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'FATM_VERSION', '1.0.0' );
define( 'FATM_URL', plugin_dir_url( __FILE__ ) );

/* ---------------------------------------------------------------- i18n */

function fatm_load_textdomain() {
	load_plugin_textdomain( 'fa-testimonials', false, dirname( plugin_basename( __FILE__ ) ) . '/languages' );
}
add_action( 'plugins_loaded', 'fatm_load_textdomain' );

/* ---------------------------------------------------------------- helpers */

function fatm_options() {
	return wp_parse_args(
		get_option( 'fatm_options', array() ),
		array(
			'layout'    => 'list',
			'jalali'    => 0,
			'fa_digits' => 0,
		)
	);
}

function fatm_fa_digits( $text ) {
	return strtr( (string) $text, array( '0' => '۰', '1' => '۱', '2' => '۲', '3' => '۳', '4' => '۴', '5' => '۵', '6' => '۶', '7' => '۷', '8' => '۸', '9' => '۹' ) );
}

function fatm_latin_digits( $text ) {
	return strtr( (string) $text, array( '۰' => '0', '۱' => '1', '۲' => '2', '۳' => '3', '۴' => '4', '۵' => '5', '۶' => '6', '۷' => '7', '۸' => '8', '۹' => '9' ) );
}

function fatm_format_date( $timestamp ) {
	$o = fatm_options();
	if ( $o['jalali'] && class_exists( 'IntlDateFormatter' ) ) {
		try {
			$tz     = wp_timezone_string();
			$tz     = preg_match( '/^[+-]\d{2}:\d{2}$/', $tz ) ? 'GMT' . $tz : $tz; // ICU rejects bare offsets such as +00:00.
			$locale = 'fa_IR@calendar=persian' . ( $o['fa_digits'] ? '' : ';numbers=latn' );
			$f      = new IntlDateFormatter( $locale, IntlDateFormatter::NONE, IntlDateFormatter::NONE, $tz, IntlDateFormatter::TRADITIONAL, 'd MMMM y' );
			$out    = $f ? $f->format( $timestamp ) : false;
			if ( false !== $out ) {
				return $out;
			}
		} catch ( Throwable $e ) {
			// fall back to Gregorian below.
		}
	}
	$d = wp_date( get_option( 'date_format' ), $timestamp );
	return $o['fa_digits'] ? fatm_fa_digits( $d ) : $d;
}

/* ---------------------------------------------------------------- post type + meta box */

function fatm_register_post_type() {
	register_post_type(
		'fatm_testimonial',
		array(
			'labels'       => array(
				'name'          => __( 'Testimonials', 'fa-testimonials' ),
				'singular_name' => __( 'Testimonial', 'fa-testimonials' ),
				'add_new_item'  => __( 'Add new testimonial', 'fa-testimonials' ),
				'edit_item'     => __( 'Edit testimonial', 'fa-testimonials' ),
				'all_items'     => __( 'All testimonials', 'fa-testimonials' ),
			),
			'public'       => true,
			'show_in_rest' => true,
			'menu_icon'    => 'dashicons-format-quote',
			'supports'     => array( 'title', 'editor' ),
		)
	);
}
add_action( 'init', 'fatm_register_post_type' );

function fatm_add_meta_box() {
	add_meta_box( 'fatm_details', __( 'Testimonial details', 'fa-testimonials' ), 'fatm_render_meta_box', 'fatm_testimonial', 'side' );
}
add_action( 'add_meta_boxes', 'fatm_add_meta_box' );

function fatm_render_meta_box( $post ) {
	wp_nonce_field( 'fatm_save', 'fatm_nonce' );
	$name   = get_post_meta( $post->ID, '_fatm_customer', true );
	$rating = (int) get_post_meta( $post->ID, '_fatm_rating', true );
	?>
	<p><label><?php esc_html_e( 'Customer name', 'fa-testimonials' ); ?><br>
	<input type="text" name="fatm_customer" class="widefat" dir="auto" value="<?php echo esc_attr( $name ); ?>"></label></p>
	<p><label><?php esc_html_e( 'Rating (1-5)', 'fa-testimonials' ); ?><br>
	<select name="fatm_rating" class="widefat">
		<?php for ( $i = 1; $i <= 5; $i++ ) : ?>
			<option value="<?php echo (int) $i; ?>" <?php selected( $rating ? $rating : 5, $i ); ?>><?php echo (int) $i; ?></option>
		<?php endfor; ?>
	</select></label></p>
	<?php
}

function fatm_save_meta( $post_id ) {
	if ( ! isset( $_POST['fatm_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['fatm_nonce'] ) ), 'fatm_save' ) ) {
		return;
	}
	if ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) {
		return;
	}
	if ( ! current_user_can( 'edit_post', $post_id ) ) {
		return;
	}
	if ( isset( $_POST['fatm_customer'] ) ) {
		update_post_meta( $post_id, '_fatm_customer', sanitize_text_field( wp_unslash( $_POST['fatm_customer'] ) ) );
	}
	if ( isset( $_POST['fatm_rating'] ) ) {
		$r = absint( fatm_latin_digits( sanitize_text_field( wp_unslash( $_POST['fatm_rating'] ) ) ) );
		update_post_meta( $post_id, '_fatm_rating', max( 1, min( 5, $r ) ) );
	}
}
add_action( 'save_post_fatm_testimonial', 'fatm_save_meta' );

/* ---------------------------------------------------------------- settings */

function fatm_settings_menu() {
	add_options_page( __( 'Testimonials settings', 'fa-testimonials' ), __( 'Testimonials', 'fa-testimonials' ), 'manage_options', 'fa-testimonials', 'fatm_settings_page' );
}
add_action( 'admin_menu', 'fatm_settings_menu' );

function fatm_sanitize_options( $in ) {
	$in = is_array( $in ) ? $in : array();
	return array(
		'layout'    => ( isset( $in['layout'] ) && 'grid' === $in['layout'] ) ? 'grid' : 'list',
		'jalali'    => empty( $in['jalali'] ) ? 0 : 1,
		'fa_digits' => empty( $in['fa_digits'] ) ? 0 : 1,
	);
}

function fatm_register_settings() {
	register_setting( 'fatm_group', 'fatm_options', array( 'type' => 'array', 'sanitize_callback' => 'fatm_sanitize_options' ) );
}
add_action( 'admin_init', 'fatm_register_settings' );

function fatm_settings_page() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	$o = fatm_options();
	?>
	<div class="wrap">
		<h1><?php esc_html_e( 'Testimonials settings', 'fa-testimonials' ); ?></h1>
		<form method="post" action="options.php">
			<?php settings_fields( 'fatm_group' ); ?>
			<table class="form-table" role="presentation">
				<tr>
					<th scope="row"><label for="fatm_layout"><?php esc_html_e( 'Default layout', 'fa-testimonials' ); ?></label></th>
					<td>
						<select id="fatm_layout" name="fatm_options[layout]">
							<option value="list" <?php selected( $o['layout'], 'list' ); ?>><?php esc_html_e( 'List', 'fa-testimonials' ); ?></option>
							<option value="grid" <?php selected( $o['layout'], 'grid' ); ?>><?php esc_html_e( 'Grid', 'fa-testimonials' ); ?></option>
						</select>
					</td>
				</tr>
				<tr>
					<th scope="row"><?php esc_html_e( 'Jalali dates', 'fa-testimonials' ); ?></th>
					<td><label><input type="checkbox" name="fatm_options[jalali]" value="1" <?php checked( $o['jalali'], 1 ); ?>> <?php esc_html_e( 'Show dates in the Jalali (Shamsi) calendar', 'fa-testimonials' ); ?></label></td>
				</tr>
				<tr>
					<th scope="row"><?php esc_html_e( 'Persian digits', 'fa-testimonials' ); ?></th>
					<td><label><input type="checkbox" name="fatm_options[fa_digits]" value="1" <?php checked( $o['fa_digits'], 1 ); ?>> <?php esc_html_e( 'Show numbers with Persian digits', 'fa-testimonials' ); ?></label></td>
				</tr>
			</table>
			<?php submit_button(); ?>
		</form>
	</div>
	<?php
}

/* ---------------------------------------------------------------- data */

function fatm_get_testimonials( $count = 5, $min_rating = 1 ) {
	return get_posts(
		array(
			'post_type'      => 'fatm_testimonial',
			'post_status'    => 'publish',
			'posts_per_page' => max( 1, min( 50, (int) $count ) ),
			'meta_query'     => array(
				array(
					'key'     => '_fatm_rating',
					'value'   => max( 1, min( 5, (int) $min_rating ) ),
					'compare' => '>=',
					'type'    => 'NUMERIC',
				),
			),
		)
	);
}

/* ---------------------------------------------------------------- shortcode */

function fatm_shortcode( $atts ) {
	$atts = shortcode_atts( array( 'count' => 5, 'min_rating' => 1 ), $atts, 'testimonials' );
	$o    = fatm_options();
	$list = fatm_get_testimonials( absint( fatm_latin_digits( $atts['count'] ) ), absint( fatm_latin_digits( $atts['min_rating'] ) ) );

	if ( ! $list ) {
		return '<p>' . esc_html__( 'No testimonials yet.', 'fa-testimonials' ) . '</p>';
	}

	wp_enqueue_style( 'fatm-style', FATM_URL . 'style.css', array(), FATM_VERSION );

	$out = '<div class="fatm fatm-' . esc_attr( $o['layout'] ) . '">';
	foreach ( $list as $p ) {
		$rating = (int) get_post_meta( $p->ID, '_fatm_rating', true );
		$name   = get_post_meta( $p->ID, '_fatm_customer', true );
		$out   .= '<blockquote class="fatm-item">';
		$out   .= '<div class="fatm-stars">' . esc_html( str_repeat( '★', $rating ) . str_repeat( '☆', 5 - $rating ) ) . '</div>';
		$out   .= '<p>' . esc_html( wp_strip_all_tags( $p->post_content ) ) . '</p>';
		$out   .= '<footer><cite dir="auto">' . esc_html( $name ) . '</cite> &middot; ' . esc_html( fatm_format_date( get_post_timestamp( $p ) ) ) . '</footer>';
		$out   .= '</blockquote>';
	}
	return $out . '</div>';
}
add_shortcode( 'testimonials', 'fatm_shortcode' );

/* ---------------------------------------------------------------- REST */

function fatm_register_rest() {
	register_rest_route(
		'fa-testimonials/v1',
		'/testimonials',
		array(
			'methods'             => 'GET',
			'permission_callback' => '__return_true',
			'callback'            => function ( $request ) {
				$items = array();
				foreach ( fatm_get_testimonials( $request->get_param( 'count' ) ? $request->get_param( 'count' ) : 10, $request->get_param( 'min_rating' ) ? $request->get_param( 'min_rating' ) : 1 ) as $p ) {
					$items[] = array(
						'id'       => $p->ID,
						'title'    => get_the_title( $p ),
						'content'  => wp_strip_all_tags( $p->post_content ),
						'customer' => get_post_meta( $p->ID, '_fatm_customer', true ),
						'rating'   => (int) get_post_meta( $p->ID, '_fatm_rating', true ),
						'date'     => gmdate( 'c', get_post_timestamp( $p ) ),
					);
				}
				return rest_ensure_response( $items );
			},
		)
	);
}
add_action( 'rest_api_init', 'fatm_register_rest' );

/* ---------------------------------------------------------------- lifecycle */

function fatm_activate() {
	fatm_register_post_type();
	flush_rewrite_rules();
}
register_activation_hook( __FILE__, 'fatm_activate' );
register_deactivation_hook( __FILE__, 'flush_rewrite_rules' );
