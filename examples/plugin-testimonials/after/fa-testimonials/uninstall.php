<?php
/**
 * Runs when the plugin is deleted from the Plugins screen.
 *
 * @package Fatm
 */

if ( ! defined( 'WP_UNINSTALL_PLUGIN' ) ) {
	exit;
}

delete_option( 'fatm_options' );
// For multisite, also loop over sites and delete per-site data here.
