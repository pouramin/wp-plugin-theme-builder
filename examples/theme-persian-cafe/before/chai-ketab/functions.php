<?php
/**
 * Chai & Ketab theme setup.
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

function chai_ketab_setup() {
	load_theme_textdomain( 'chai-ketab', get_template_directory() . '/languages' );
}
add_action( 'after_setup_theme', 'chai_ketab_setup' );
