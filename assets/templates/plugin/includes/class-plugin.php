<?php
/**
 * Plugin bootstrap.
 *
 * @package __NS__
 */

namespace __NS__;

defined( 'ABSPATH' ) || exit;

/**
 * Wires every feature of the plugin together.
 */
final class Plugin {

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
	 * Private constructor: use Plugin::instance().
	 */
	private function __construct() {}

	/**
	 * Register hooks. Never call translation functions before `init`.
	 *
	 * @return void
	 */
	public function hooks() {
		add_action( 'init', array( $this, 'load_textdomain' ) );

		( new Settings_Page() )->hooks();
		( new Shortcode() )->hooks();
	}

	/**
	 * Load bundled translations (e.g. languages/__SLUG__-fa_IR.mo).
	 *
	 * @return void
	 */
	public function load_textdomain() {
		load_plugin_textdomain( '__SLUG__', false, dirname( plugin_basename( __CONST___FILE ) ) . '/languages' );
	}

	/**
	 * Activation: set defaults without overwriting existing values.
	 *
	 * @return void
	 */
	public static function activate() {
		add_option(
			Settings_Page::OPTION,
			array(
				'enabled'  => 1,
				'greeting' => '',
			),
			'',
			false
		);
	}

	/**
	 * Deactivation: clean transient/scheduled state only, never user data.
	 *
	 * @return void
	 */
	public static function deactivate() {}
}
