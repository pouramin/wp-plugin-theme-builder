<?php
/**
 * Plugin Name:       __NAME__
 * Plugin URI:        __URI__
 * Description:       __DESC__
 * Version:           0.1.0
 * Requires at least: 6.5
 * Requires PHP:      7.4
 * Requires Plugins:  elementor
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

require_once __CONST___PATH . 'includes/class-plugin.php';

Plugin::instance()->hooks();
