<?php
/**
 * Plugin bootstrap.
 *
 * @package Fatm
 */

namespace Fatm;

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

		( new Post_Type() )->hooks();
		( new Meta_Box() )->hooks();
		( new Settings_Page() )->hooks();
		( new Shortcode() )->hooks();
		( new Rest_Api() )->hooks();
	}

	/**
	 * Load bundled translations (e.g. languages/fa-testimonials-fa_IR.mo).
	 *
	 * @return void
	 */
	public function load_textdomain() {
		load_plugin_textdomain( 'fa-testimonials', false, dirname( plugin_basename( FATM_FILE ) ) . '/languages' );
	}

	/**
	 * Activation: set defaults without overwriting existing values.
	 *
	 * @return void
	 */
	public static function activate() {
		add_option( Settings_Page::OPTION, Settings_Page::defaults(), '', false );

		// Register the post type first so its rewrite rules exist when we flush.
		( new Post_Type() )->register();
		flush_rewrite_rules();
	}

	/**
	 * Deactivation: clean transient/scheduled state only, never user data.
	 *
	 * @return void
	 */
	public static function deactivate() {
		flush_rewrite_rules();
	}
}
