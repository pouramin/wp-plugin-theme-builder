<?php
/**
 * Plugin Name:       __NAME__
 * Plugin URI:        __URI__
 * Description:       __DESC__
 * Version:           0.1.0
 * Requires at least: 6.5
 * Requires PHP:      7.4
 * Author:            __AUTHOR__
 * License:           GPL-2.0-or-later
 * License URI:       https://www.gnu.org/licenses/gpl-2.0.html
 * Text Domain:       __SLUG__
 * Domain Path:       /languages
 *
 * @package __NS__
 */

namespace __NS__;

defined( 'ABSPATH' ) || exit;

define( '__CONST___VERSION', '0.1.0' );
define( '__CONST___FILE', __FILE__ );
define( '__CONST___PATH', plugin_dir_path( __FILE__ ) );
define( '__CONST___URL', plugin_dir_url( __FILE__ ) );

/**
 * Tiny autoloader: __NS__\Foo_Bar => includes/class-foo-bar.php
 */
spl_autoload_register(
	static function ( $class_name ) {
		$prefix = __NAMESPACE__ . '\\';
		if ( 0 !== strpos( $class_name, $prefix ) ) {
			return;
		}
		$relative = substr( $class_name, strlen( $prefix ) );
		$file     = __CONST___PATH . 'includes/class-' . strtolower( str_replace( '_', '-', $relative ) ) . '.php';
		if ( is_readable( $file ) ) {
			require_once $file;
		}
	}
);

register_activation_hook( __FILE__, array( Plugin::class, 'activate' ) );
register_deactivation_hook( __FILE__, array( Plugin::class, 'deactivate' ) );

Plugin::instance()->hooks();
