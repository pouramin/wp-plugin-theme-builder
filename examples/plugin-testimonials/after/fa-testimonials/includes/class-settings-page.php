<?php
/**
 * Settings page built on the Settings API (nonce + capability handled by core).
 *
 * @package Fatm
 */

namespace Fatm;

defined( 'ABSPATH' ) || exit;

/**
 * Admin settings screen under Settings.
 */
class Settings_Page {

	const OPTION = 'fatm_options';
	const GROUP  = 'fatm_group';
	const SLUG   = 'fa-testimonials';

	/**
	 * Default option values.
	 *
	 * @return array
	 */
	public static function defaults() {
		return array(
			'layout'    => 'list',
			'jalali'    => 0,
			'fa_digits' => 0,
		);
	}

	/**
	 * Saved options merged over the defaults.
	 *
	 * @return array
	 */
	public static function get_options() {
		$saved = get_option( self::OPTION, array() );
		return wp_parse_args( is_array( $saved ) ? $saved : array(), self::defaults() );
	}

	/**
	 * Register hooks.
	 *
	 * @return void
	 */
	public function hooks() {
		add_action( 'admin_menu', array( $this, 'add_menu' ) );
		add_action( 'admin_init', array( $this, 'register' ) );
		add_action( 'admin_enqueue_scripts', array( $this, 'enqueue' ) );
		add_filter( 'plugin_action_links_' . plugin_basename( FATM_FILE ), array( $this, 'action_links' ) );
	}

	/**
	 * Add the page under Settings.
	 *
	 * @return void
	 */
	public function add_menu() {
		add_options_page(
			__( 'Testimonials settings', 'fa-testimonials' ),
			__( 'Testimonials', 'fa-testimonials' ),
			'manage_options',
			self::SLUG,
			array( $this, 'render' )
		);
	}

	/**
	 * Register the option, section and fields.
	 *
	 * @return void
	 */
	public function register() {
		register_setting(
			self::GROUP,
			self::OPTION,
			array(
				'type'              => 'array',
				'sanitize_callback' => array( $this, 'sanitize' ),
				'default'           => self::defaults(),
			)
		);

		add_settings_section( 'main', '', '__return_false', self::SLUG );

		add_settings_field( 'layout', __( 'Default layout', 'fa-testimonials' ), array( $this, 'field_layout' ), self::SLUG, 'main' );
		add_settings_field( 'jalali', __( 'Jalali dates', 'fa-testimonials' ), array( $this, 'field_jalali' ), self::SLUG, 'main' );
		add_settings_field( 'fa_digits', __( 'Persian digits', 'fa-testimonials' ), array( $this, 'field_fa_digits' ), self::SLUG, 'main' );
	}

	/**
	 * Sanitize on save. Core already unslashes the input; do not unslash again.
	 *
	 * @param mixed $input Raw submitted value.
	 * @return array
	 */
	public function sanitize( $input ) {
		$input  = is_array( $input ) ? $input : array();
		$layout = isset( $input['layout'] ) ? sanitize_key( $input['layout'] ) : 'list';

		return array(
			'layout'    => in_array( $layout, array( 'list', 'grid' ), true ) ? $layout : 'list',
			'jalali'    => empty( $input['jalali'] ) ? 0 : 1,
			'fa_digits' => empty( $input['fa_digits'] ) ? 0 : 1,
		);
	}

	/**
	 * Layout select.
	 *
	 * @return void
	 */
	public function field_layout() {
		$options = self::get_options();
		?>
		<select id="fa-testimonials-layout" name="<?php echo esc_attr( self::OPTION ); ?>[layout]">
			<option value="list" <?php selected( $options['layout'], 'list' ); ?>><?php esc_html_e( 'List', 'fa-testimonials' ); ?></option>
			<option value="grid" <?php selected( $options['layout'], 'grid' ); ?>><?php esc_html_e( 'Grid', 'fa-testimonials' ); ?></option>
		</select>
		<?php
	}

	/**
	 * Jalali checkbox.
	 *
	 * @return void
	 */
	public function field_jalali() {
		$options = self::get_options();
		?>
		<label>
			<input type="checkbox" id="fa-testimonials-jalali" name="<?php echo esc_attr( self::OPTION ); ?>[jalali]" value="1" <?php checked( ! empty( $options['jalali'] ) ); ?> />
			<?php esc_html_e( 'Show dates in the Jalali (Shamsi) calendar', 'fa-testimonials' ); ?>
		</label>
		<?php if ( ! class_exists( '\IntlDateFormatter' ) ) : ?>
			<p class="description"><?php esc_html_e( 'The PHP intl extension is missing on this server, so Gregorian dates are shown instead.', 'fa-testimonials' ); ?></p>
		<?php endif; ?>
		<?php
	}

	/**
	 * Persian digits checkbox.
	 *
	 * @return void
	 */
	public function field_fa_digits() {
		$options = self::get_options();
		?>
		<label>
			<input type="checkbox" id="fa-testimonials-fa-digits" name="<?php echo esc_attr( self::OPTION ); ?>[fa_digits]" value="1" <?php checked( ! empty( $options['fa_digits'] ) ); ?> />
			<?php esc_html_e( 'Show numbers with Persian digits', 'fa-testimonials' ); ?>
		</label>
		<?php
	}

	/**
	 * Render the page.
	 *
	 * @return void
	 */
	public function render() {
		if ( ! current_user_can( 'manage_options' ) ) {
			return;
		}
		?>
		<div class="wrap fa-testimonials-wrap">
			<h1><?php echo esc_html( get_admin_page_title() ); ?></h1>
			<form action="options.php" method="post">
				<?php
				settings_fields( self::GROUP );
				do_settings_sections( self::SLUG );
				submit_button( __( 'Save Changes', 'fa-testimonials' ) );
				?>
			</form>
		</div>
		<?php
	}

	/**
	 * Load admin CSS only on our screen.
	 *
	 * @param string $hook_suffix Current admin page.
	 * @return void
	 */
	public function enqueue( $hook_suffix ) {
		if ( 'settings_page_' . self::SLUG !== $hook_suffix ) {
			return;
		}
		wp_enqueue_style( 'fa-testimonials-admin', FATM_URL . 'assets/css/admin.css', array(), FATM_VERSION );
	}

	/**
	 * Add a "Settings" link on the Plugins screen.
	 *
	 * @param array $links Existing links.
	 * @return array
	 */
	public function action_links( $links ) {
		$url = admin_url( 'options-general.php?page=' . self::SLUG );
		array_unshift( $links, '<a href="' . esc_url( $url ) . '">' . esc_html__( 'Settings', 'fa-testimonials' ) . '</a>' );
		return $links;
	}
}
