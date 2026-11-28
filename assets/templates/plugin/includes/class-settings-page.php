<?php
/**
 * Settings page built on the Settings API (nonce + capability handled by core).
 *
 * @package __NS__
 */

namespace __NS__;

defined( 'ABSPATH' ) || exit;

/**
 * Admin settings screen under Settings.
 */
class Settings_Page {

	const OPTION = '__PREFIX___options';
	const GROUP  = '__PREFIX___group';
	const SLUG   = '__SLUG__';

	/**
	 * Register hooks.
	 *
	 * @return void
	 */
	public function hooks() {
		add_action( 'admin_menu', array( $this, 'add_menu' ) );
		add_action( 'admin_init', array( $this, 'register' ) );
		add_action( 'admin_enqueue_scripts', array( $this, 'enqueue' ) );
		add_filter( 'plugin_action_links_' . plugin_basename( __CONST___FILE ), array( $this, 'action_links' ) );
	}

	/**
	 * Add the page under Settings.
	 *
	 * @return void
	 */
	public function add_menu() {
		add_options_page(
			__( 'Example settings', '__SLUG__' ),
			__( 'Example settings', '__SLUG__' ),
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
				'default'           => array(
					'enabled'  => 1,
					'greeting' => '',
				),
			)
		);

		add_settings_section( 'main', '', '__return_false', self::SLUG );

		add_settings_field( 'enabled', __( 'Enable greeting', '__SLUG__' ), array( $this, 'field_enabled' ), self::SLUG, 'main' );
		add_settings_field( 'greeting', __( 'Greeting text', '__SLUG__' ), array( $this, 'field_greeting' ), self::SLUG, 'main' );
	}

	/**
	 * Sanitize on save. Core already unslashes the input; do not unslash again.
	 *
	 * @param mixed $input Raw submitted value.
	 * @return array
	 */
	public function sanitize( $input ) {
		$input = is_array( $input ) ? $input : array();

		return array(
			'enabled'  => empty( $input['enabled'] ) ? 0 : 1,
			'greeting' => isset( $input['greeting'] ) ? sanitize_text_field( $input['greeting'] ) : '',
		);
	}

	/**
	 * Checkbox field.
	 *
	 * @return void
	 */
	public function field_enabled() {
		$options = get_option( self::OPTION, array() );
		printf(
			'<input type="checkbox" id="__SLUG__-enabled" name="%1$s[enabled]" value="1" %2$s />',
			esc_attr( self::OPTION ),
			checked( ! empty( $options['enabled'] ), true, false )
		);
	}

	/**
	 * Text field.
	 *
	 * @return void
	 */
	public function field_greeting() {
		$options = get_option( self::OPTION, array() );
		printf(
			'<input type="text" class="regular-text" id="__SLUG__-greeting" name="%1$s[greeting]" value="%2$s" />',
			esc_attr( self::OPTION ),
			esc_attr( isset( $options['greeting'] ) ? $options['greeting'] : '' )
		);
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
		<div class="wrap __SLUG__-wrap">
			<h1><?php echo esc_html( get_admin_page_title() ); ?></h1>
			<form action="options.php" method="post">
				<?php
				settings_fields( self::GROUP );
				do_settings_sections( self::SLUG );
				submit_button( __( 'Save Changes', '__SLUG__' ) );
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
		wp_enqueue_style( '__SLUG__-admin', __CONST___URL . 'assets/css/admin.css', array(), __CONST___VERSION );
	}

	/**
	 * Add a "Settings" link on the Plugins screen.
	 *
	 * @param array $links Existing links.
	 * @return array
	 */
	public function action_links( $links ) {
		$url = admin_url( 'options-general.php?page=' . self::SLUG );
		array_unshift( $links, '<a href="' . esc_url( $url ) . '">' . esc_html__( 'Settings', '__SLUG__' ) . '</a>' );
		return $links;
	}
}
