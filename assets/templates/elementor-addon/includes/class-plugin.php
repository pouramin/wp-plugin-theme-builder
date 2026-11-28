<?php
/**
 * Addon bootstrap: dependency checks + Elementor registrations.
 *
 * @package __NS__
 */

namespace __NS__;

defined( 'ABSPATH' ) || exit;

/**
 * Loads the addon only when a compatible Elementor is present.
 */
final class Plugin {

	const MIN_ELEMENTOR = '3.20.0';
	const MIN_PHP       = '7.4';

	/**
	 * Singleton instance.
	 *
	 * @var Plugin|null
	 */
	private static $instance = null;

	/**
	 * Get the single instance.
	 *
	 * @return Plugin
	 */
	public static function instance() {
		if ( null === self::$instance ) {
			self::$instance = new self();
		}
		return self::$instance;
	}

	/**
	 * Private constructor.
	 */
	private function __construct() {}

	/**
	 * Register hooks.
	 *
	 * Boot on `elementor/loaded` (fires once Elementor is ready, whatever the
	 * plugin load order). A late `plugins_loaded` check reports a missing Elementor.
	 *
	 * @return void
	 */
	public function hooks() {
		add_action( 'init', array( $this, 'load_textdomain' ) );
		add_action( 'elementor/loaded', array( $this, 'boot' ) );
		add_action( 'plugins_loaded', array( $this, 'check_dependencies' ), 20 );
	}

	/**
	 * Load bundled translations.
	 *
	 * @return void
	 */
	public function load_textdomain() {
		load_plugin_textdomain( '__SLUG__', false, dirname( plugin_basename( __CONST___FILE ) ) . '/languages' );
	}

	/**
	 * Show an admin notice when Elementor is missing or too old.
	 *
	 * @return void
	 */
	public function check_dependencies() {
		if ( ! did_action( 'elementor/loaded' ) ) {
			add_action( 'admin_notices', array( $this, 'notice_missing_elementor' ) );
			return;
		}
		if ( ! $this->is_compatible() ) {
			add_action( 'admin_notices', array( $this, 'notice_old_version' ) );
		}
	}

	/**
	 * Compatibility gate.
	 *
	 * @return bool
	 */
	private function is_compatible() {
		return defined( 'ELEMENTOR_VERSION' )
			&& version_compare( ELEMENTOR_VERSION, self::MIN_ELEMENTOR, '>=' )
			&& version_compare( PHP_VERSION, self::MIN_PHP, '>=' );
	}

	/**
	 * Hook into Elementor once we know it is safe.
	 *
	 * @return void
	 */
	public function boot() {
		if ( ! $this->is_compatible() ) {
			return;
		}
		add_action( 'elementor/elements/categories_registered', array( $this, 'register_category' ) );
		add_action( 'elementor/frontend/after_register_styles', array( $this, 'register_styles' ) );
		add_action( 'elementor/widgets/register', array( $this, 'register_widgets' ) );
	}

	/**
	 * Add our own panel category.
	 *
	 * @param \Elementor\Elements_Manager $elements_manager Elementor elements manager.
	 * @return void
	 */
	public function register_category( $elements_manager ) {
		$elements_manager->add_category(
			'__SLUG__',
			array(
				'title' => esc_html__( '__NAME__', '__SLUG__' ),
				'icon'  => 'eicon-apps',
			)
		);
	}

	/**
	 * Register widget styles (loaded only on pages that use the widget).
	 *
	 * @return void
	 */
	public function register_styles() {
		wp_register_style( '__SLUG__-hello', __CONST___URL . 'assets/css/hello-widget.css', array(), __CONST___VERSION );
	}

	/**
	 * Register widgets. Widget files extend Elementor classes, so they are
	 * required here and never earlier.
	 *
	 * @param \Elementor\Widgets_Manager $widgets_manager Elementor widgets manager.
	 * @return void
	 */
	public function register_widgets( $widgets_manager ) {
		require_once __CONST___PATH . 'widgets/class-hello-widget.php';
		$widgets_manager->register( new Widgets\Hello_Widget() );
	}

	/**
	 * Notice: Elementor missing.
	 *
	 * @return void
	 */
	public function notice_missing_elementor() {
		if ( ! current_user_can( 'activate_plugins' ) ) {
			return;
		}
		printf(
			'<div class="notice notice-warning"><p>%s</p></div>',
			esc_html(
				sprintf(
					/* translators: 1: this plugin's name, 2: required plugin name. */
					__( '%1$s requires %2$s to be installed and activated.', '__SLUG__' ),
					'__NAME__',
					'Elementor'
				)
			)
		);
	}

	/**
	 * Notice: Elementor or PHP too old.
	 *
	 * @return void
	 */
	public function notice_old_version() {
		if ( ! current_user_can( 'activate_plugins' ) ) {
			return;
		}
		printf(
			'<div class="notice notice-warning"><p>%s</p></div>',
			esc_html(
				sprintf(
					/* translators: 1: this plugin's name, 2: required plugin name, 3: minimum version. */
					__( '%1$s requires %2$s version %3$s or newer.', '__SLUG__' ),
					'__NAME__',
					'Elementor',
					self::MIN_ELEMENTOR
				)
			)
		);
	}
}
