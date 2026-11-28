<?php
/**
 * Plugin Name:       FA Testimonials
 * Plugin URI:        https://github.com/pouramin/wp-plugin-theme-builder
 * Description:       Customer testimonials with star ratings, a list or grid shortcode, a REST endpoint and optional Jalali dates. English and Persian.
 * Version:           0.1.0
 * Requires at least: 6.5
 * Requires PHP:      7.4
 * Author:            pouramin
 * License:           GPL-2.0-or-later
 * License URI:       https://www.gnu.org/licenses/gpl-2.0.html
 * Text Domain:       fa-testimonials
 * Domain Path:       /languages
 *
 * @package Fatm
 */

namespace Fatm;

defined( 'ABSPATH' ) || exit;

define( 'FATM_VERSION', '0.1.0' );
define( 'FATM_FILE', __FILE__ );
define( 'FATM_PATH', plugin_dir_path( __FILE__ ) );
define( 'FATM_URL', plugin_dir_url( __FILE__ ) );

/**
 * Tiny autoloader: Fatm\Foo_Bar => includes/class-foo-bar.php
 */
spl_autoload_register(
	static function ( $class_name ) {
		$prefix = __NAMESPACE__ . '\\';
		if ( 0 !== strpos( $class_name, $prefix ) ) {
			return;
		}
		$relative = substr( $class_name, strlen( $prefix ) );
		$file     = FATM_PATH . 'includes/class-' . strtolower( str_replace( '_', '-', $relative ) ) . '.php';
		if ( is_readable( $file ) ) {
			require_once $file;
		}
	}
);

register_activation_hook( __FILE__, array( Plugin::class, 'activate' ) );
register_deactivation_hook( __FILE__, array( Plugin::class, 'deactivate' ) );

Plugin::instance()->hooks();
