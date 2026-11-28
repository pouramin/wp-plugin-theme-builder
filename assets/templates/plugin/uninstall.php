<?php
/**
 * Runs when the plugin is deleted from the Plugins screen.
 *
 * @package __NS__
 */

if ( ! defined( 'WP_UNINSTALL_PLUGIN' ) ) {
	exit;
}

delete_option( '__PREFIX___options' );
// For multisite, also loop over sites and delete per-site data here.
