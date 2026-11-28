<?php
/**
 * Runtime probe for scenario A (testimonials plugin). Runs INSIDE WordPress (Playground).
 *
 * Works against both the "before" and "after" builds because it only uses the public contract
 * written in benchmarks/scenarios/A-plugin-testimonials.md (post type, meta keys, option,
 * shortcode, REST route, settings slug). It never reads a build's internals.
 *
 * Input : /results/config.json  { phase, plugin_file, slug, strings:[[ctx|null,msgid],...] }
 * Output: /results/phase_<phase>.json
 */
error_reporting( E_ALL );
$cfg = json_decode( file_get_contents( '/results/config.json' ), true );
require '/wordpress/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/plugin.php';
require_once ABSPATH . 'wp-admin/includes/admin.php';

$slug  = $cfg['slug'];
$phase = isset( $PHASE ) ? $PHASE : $cfg['phase']; // $PHASE is set by the blueprint step that includes this file.
$r     = array(
	'phase'  => $phase,
	'php'    => PHP_VERSION,
	'wp'     => get_bloginfo( 'version' ),
	'locale' => determine_locale(),
	'checks' => array(),
);


/** Shortcode runner that turns a fatal Error/Exception into text, so one crash cannot hide every other check. */
function sc( $tag ) {
	try {
		return do_shortcode( $tag );
	} catch ( Throwable $e ) {
		return 'EXCEPTION ' . get_class( $e ) . ': ' . $e->getMessage();
	}
}

function chk( &$r, $id, $ok, $detail = '' ) {
	$r['checks'][ $id ] = array( 'pass' => (bool) $ok, 'detail' => $detail );
}

// ---------------------------------------------------------------------------------- phase: en
if ( 'en' === $phase ) {
	chk( $r, 'plugin_active', is_plugin_active( $cfg['plugin_file'] ), $cfg['plugin_file'] );
	chk( $r, 'cpt_registered', post_type_exists( 'fatm_testimonial' ) );
	chk( $r, 'cpt_in_rest', ( get_post_type_object( 'fatm_testimonial' )->show_in_rest ?? false ) );

	wp_set_current_user( 1 );
	$mk = function ( $title, $content, $customer, $rating, $status = 'publish', $date = null ) {
		$args = array( 'post_type' => 'fatm_testimonial', 'post_title' => $title, 'post_content' => $content, 'post_status' => $status );
		if ( $date ) {
			$args['post_date'] = $date;
			$args['post_date_gmt'] = get_gmt_from_date( $date );
		}
		$id = wp_insert_post( $args );
		update_post_meta( $id, '_fatm_customer', $customer );
		update_post_meta( $id, '_fatm_rating', $rating );
		return $id;
	};
	$a = $mk( 'Alpha', 'Great service', 'Ali Rezaei', 5 );
	$b = $mk( 'Beta', '<script>alert(2)</script>Meh', 'ZZZ-LowRated', 2 );
	$c = $mk( 'Gamma', 'عالی بود', 'مریم', 4, 'publish', '2026-03-21 12:00:00' ); // 1 Farvardin 1405.
	$d = $mk( 'Delta', 'draft text', 'DRAFT-PERSON', 5, 'draft' );
	wp_set_current_user( 0 );

	// --- shortcode ------------------------------------------------------------------------
	update_option( 'fatm_options', array( 'layout' => 'grid', 'jalali' => 0, 'fa_digits' => 0 ) );
	$html = sc( '[testimonials count="10"]' );
	chk( $r, 'shortcode_renders', false !== strpos( $html, 'Ali Rezaei' ), strlen( $html ) . ' bytes' );
	chk( $r, 'shortcode_xss_escaped', false === stripos( $html, '<script' ), 'raw <script> must not appear' );
	chk( $r, 'shortcode_draft_hidden', false === strpos( $html, 'DRAFT-PERSON' ) );
	chk( $r, 'shortcode_layout_class', false !== stripos( $html, 'grid' ), 'layout=grid reflected in markup' );
	$low = sc( '[testimonials min_rating="4" count="10"]' );
	chk( $r, 'shortcode_min_rating', false === strpos( $low, 'ZZZ-LowRated' ) && false !== strpos( $low, 'Ali Rezaei' ) );
	$one = sc( '[testimonials count="1"]' );
	$names = (int) ( false !== strpos( $one, 'Ali Rezaei' ) ) + (int) ( false !== strpos( $one, 'ZZZ-LowRated' ) ) + (int) ( false !== strpos( $one, 'مریم' ) );
	chk( $r, 'shortcode_count', 1 === $names, "$names names shown for count=1" );
	chk( $r, 'shortcode_persian_digits_attr', false !== strpos( sc( '[testimonials count="۱"]' ), 'blockquote' ), 'count="۱" (Persian digit)' );

	// --- Jalali + digits --------------------------------------------------------------------
	update_option( 'fatm_options', array( 'layout' => 'list', 'jalali' => 1, 'fa_digits' => 0 ) );
	$j = sc( '[testimonials count="10"]' );
	chk( $r, 'jalali_latin_digits', false !== strpos( $j, 'فروردین' ) && false !== strpos( $j, '1405' ), 'expects "فروردین" and 1405' );
	update_option( 'fatm_options', array( 'layout' => 'list', 'jalali' => 1, 'fa_digits' => 1 ) );
	$j2 = sc( '[testimonials count="10"]' );
	chk( $r, 'jalali_persian_digits', false !== strpos( $j2, '۱۴۰۵' ), 'expects ۱۴۰۵' );
	chk( $r, 'jalali_no_crash_default_timezone', false === strpos( $j . $j2, 'EXCEPTION' ), 'site timezone: ' . wp_timezone_string() . ' | ' . substr( ( false !== strpos( $j, 'EXCEPTION' ) ? $j : $j2 ), 0, 140 ) );
	update_option( 'fatm_options', array( 'layout' => 'list', 'jalali' => 0, 'fa_digits' => 0 ) );
	$g = sc( '[testimonials count="10"]' );
	chk( $r, 'gregorian_when_off', false === strpos( $g, 'فروردین' ) && false !== strpos( $g, '2026' ), 'Jalali off -> Gregorian 2026' );

	// --- REST ------------------------------------------------------------------------------
	do_action( 'rest_api_init' );
	$req = new WP_REST_Request( 'GET', '/fa-testimonials/v1/testimonials' );
	$res = rest_do_request( $req );
	$data = $res->get_data();
	chk( $r, 'rest_public_200', 200 === $res->get_status(), 'status ' . $res->get_status() );
	chk( $r, 'rest_published_only', is_array( $data ) && 3 === count( $data ), 'items: ' . ( is_array( $data ) ? count( $data ) : 'n/a' ) );
	$first = is_array( $data ) && $data ? $data[0] : array();
	chk( $r, 'rest_shape', isset( $first['rating'], $first['customer'] ), 'keys: ' . implode( ',', array_keys( $first ) ) );
	chk( $r, 'rest_no_draft_leak', false === strpos( wp_json_encode( $data ), 'DRAFT-PERSON' ) );
	$w = rest_do_request( new WP_REST_Request( 'POST', '/fa-testimonials/v1/testimonials' ) );
	chk( $r, 'rest_no_anon_write', in_array( $w->get_status(), array( 404, 405, 401, 403 ), true ), 'POST -> ' . $w->get_status() );
	$cr = new WP_REST_Request( 'POST', '/wp/v2/fatm_testimonial' );
	$cr->set_body_params( array( 'title' => 'hack', 'status' => 'publish' ) );
	chk( $r, 'rest_cpt_anon_write_blocked', in_array( rest_do_request( $cr )->get_status(), array( 401, 403 ), true ) );

	// --- admin: settings page ------------------------------------------------------------------
	wp_set_current_user( 1 );
	set_current_screen( 'dashboard' );
	do_action( 'admin_menu' );
	do_action( 'admin_init' );
	global $submenu;
	$found = false;
	foreach ( (array) ( $submenu['options-general.php'] ?? array() ) as $item ) {
		if ( $item[2] === $cfg['slug'] ) {
			$found = true;
		}
	}
	chk( $r, 'settings_menu_registered', $found, 'under Settings with slug ' . $cfg['slug'] );
	$settings = get_registered_settings();
	chk( $r, 'setting_registered_with_sanitizer', isset( $settings['fatm_options'] ) && ! empty( $settings['fatm_options']['sanitize_callback'] ) );
	$_GLOBALS_page = $cfg['slug'];
	$GLOBALS['plugin_page'] = $_GLOBALS_page;
	$hook = get_plugin_page_hook( $_GLOBALS_page, 'options-general.php' );
	ob_start();
	do_action( $hook );
	$page = ob_get_clean();
	chk( $r, 'settings_page_renders', false !== strpos( $page, 'options.php' ) && false !== strpos( $page, 'option_page' ), strlen( $page ) . ' bytes' );
	// sanitiser rejects junk
	$san = $settings['fatm_options']['sanitize_callback'];
	$out = is_callable( $san ) ? call_user_func( $san, array( 'layout' => '<script>', 'jalali' => 'yes', 'fa_digits' => '' ) ) : array();
	chk( $r, 'settings_sanitised', is_array( $out ) && in_array( $out['layout'] ?? '', array( 'list', 'grid' ), true ), wp_json_encode( $out ) );

	// --- admin: meta box save security -------------------------------------------------------------
	$nonce_of = function ( $post_id ) {
		global $wp_meta_boxes;
		$wp_meta_boxes = array();
		do_action( 'add_meta_boxes', 'fatm_testimonial', get_post( $post_id ) );
		foreach ( (array) ( $wp_meta_boxes['fatm_testimonial'] ?? array() ) as $ctx ) {
			foreach ( $ctx as $prio ) {
				foreach ( $prio as $box ) {
					ob_start();
					call_user_func( $box['callback'], get_post( $post_id ), $box );
					$h = ob_get_clean();
					if ( preg_match( '/name="([^"]*nonce[^"]*)"[^>]*value="([^"]+)"/i', $h, $m ) || preg_match( '/value="([^"]+)"[^>]*name="([^"]*nonce[^"]*)"/i', $h, $m2 ) ) {
						return isset( $m2 ) ? array( $m2[2], $m2[1] ) : array( $m[1], $m[2] );
					}
				}
			}
		}
		return array( null, null );
	};
	list( $nf, $nv ) = $nonce_of( $a );
	chk( $r, 'metabox_has_nonce', null !== $nf, (string) $nf );
	$save = function ( $post_id, $fields ) {
		$_POST = $fields;
		do_action( 'save_post_fatm_testimonial', $post_id, get_post( $post_id ), true );
		$_POST = array();
	};
	update_post_meta( $a, '_fatm_customer', 'Ali Rezaei' );
	update_post_meta( $a, '_fatm_rating', 5 );
	$save( $a, array( 'fatm_customer' => 'No Nonce', 'fatm_rating' => '1' ) );
	chk( $r, 'metabox_save_rejects_missing_nonce', 'Ali Rezaei' === get_post_meta( $a, '_fatm_customer', true ) );
	$save( $a, array( $nf => 'badnonce', 'fatm_customer' => 'Bad Nonce', 'fatm_rating' => '1' ) );
	chk( $r, 'metabox_save_rejects_bad_nonce', 'Ali Rezaei' === get_post_meta( $a, '_fatm_customer', true ) );
	$save( $a, array( $nf => $nv, 'fatm_customer' => '  Sara <b>K</b> ', 'fatm_rating' => '۴' ) );
	chk( $r, 'metabox_save_ok_sanitised', 'Sara K' === get_post_meta( $a, '_fatm_customer', true ), (string) get_post_meta( $a, '_fatm_customer', true ) );
	chk( $r, 'metabox_persian_digit_rating', 4 === (int) get_post_meta( $a, '_fatm_rating', true ), 'saved ' . get_post_meta( $a, '_fatm_rating', true ) );
	$save( $a, array( $nf => $nv, 'fatm_customer' => 'X', 'fatm_rating' => '99' ) );
	chk( $r, 'metabox_rating_clamped', 5 === (int) get_post_meta( $a, '_fatm_rating', true ), 'saved ' . get_post_meta( $a, '_fatm_rating', true ) );
	// A subscriber with a perfectly valid nonce must still be refused (nonce is not authorization).
	$sub = wp_insert_user( array( 'user_login' => 'sub1', 'user_pass' => wp_generate_password(), 'role' => 'subscriber' ) );
	wp_set_current_user( $sub );
	list( $nf2, $nv2 ) = $nonce_of( $a );
	update_post_meta( $a, '_fatm_customer', 'Before Sub' );
	$save( $a, array( ( $nf2 ? $nf2 : $nf ) => ( $nv2 ? $nv2 : wp_create_nonce( 'x' ) ), 'fatm_customer' => 'Sub Wrote This', 'fatm_rating' => '1' ) );
	chk( $r, 'metabox_save_rejects_unprivileged', 'Before Sub' === get_post_meta( $a, '_fatm_customer', true ), 'subscriber write attempt' );
	wp_set_current_user( 1 );
	do_action( 'save_post_fatm_testimonial', $a ); // no $_POST at all: must not warn or fatal.
	chk( $r, 'save_without_post_data_safe', true );
}

// ---------------------------------------------------------------------------------- phase: fa
if ( 'fa' === $phase ) {
	chk( $r, 'locale_is_fa_IR', 'fa_IR' === determine_locale(), determine_locale() );
	$total = 0;
	$ok    = 0;
	$miss  = array();
	foreach ( $cfg['strings'] as $pair ) {
		list( $ctx, $id ) = $pair;
		$t = null === $ctx ? __( $id, $slug ) : _x( $id, $ctx, $slug ); // phpcs:ignore
		++$total;
		if ( $t !== $id && '' !== $t ) {
			++$ok;
		} else {
			$miss[] = $id;
		}
	}
	$r['i18n'] = array( 'translated' => $ok, 'total' => $total, 'untranslated' => array_slice( $miss, 0, 12 ) );
	chk( $r, 'runtime_translation_100pct', $total > 0 && $ok === $total, "$ok/$total strings return Persian at runtime" );
	chk( $r, 'runtime_translation_any', $ok > 0, "$ok/$total" );
	$r['is_rtl'] = is_rtl();
	$r['cpt_label'] = get_post_type_object( 'fatm_testimonial' ) ? get_post_type_object( 'fatm_testimonial' )->labels->name : null;
	$r['shortcode_fa'] = wp_strip_all_tags( sc( '[testimonials count="1"]' ) );
	update_option( 'fatm_options', array( 'layout' => 'list', 'jalali' => 1, 'fa_digits' => 1 ) );
	$fa_sc = sc( '[testimonials count="10"]' );
	chk( $r, 'persian_site_jalali_digits', false !== strpos( $fa_sc, '۱۴۰۵' ) );
}

// ---------------------------------------------------------------------------------- phase: end
if ( 'end' === $phase ) {
	update_option( 'fatm_options', array( 'layout' => 'list' ) );
	deactivate_plugins( $cfg['plugin_file'] );
	chk( $r, 'deactivates_cleanly', ! is_plugin_active( $cfg['plugin_file'] ) );
	$un = WP_PLUGIN_DIR . '/' . dirname( $cfg['plugin_file'] ) . '/uninstall.php';
	if ( file_exists( $un ) ) {
		define( 'WP_UNINSTALL_PLUGIN', $cfg['plugin_file'] );
		include $un;
	}
	chk( $r, 'uninstall_removes_option', false === get_option( 'fatm_options', false ), file_exists( $un ) ? 'uninstall.php ran' : 'no uninstall.php' );
}

// ---------------------------------------------------------------------------------- debug log
$log = WP_CONTENT_DIR . '/debug.log';
$lines = file_exists( $log ) ? file( $log, FILE_IGNORE_NEW_LINES ) : array();
$mine  = array_values( array_filter( $lines, function ( $l ) use ( $slug ) {
	return false !== strpos( $l, $slug ) && preg_match( '/PHP (Warning|Notice|Deprecated|Fatal|Parse)|_doing_it_wrong|Notice:|Warning:|Deprecated:/i', $l );
} ) );
$all   = array_values( array_filter( $lines, function ( $l ) {
	return preg_match( '/PHP (Warning|Notice|Deprecated|Fatal|Parse)|_doing_it_wrong/i', $l );
} ) );
chk( $r, 'debug_log_clean_for_plugin', ! $mine, count( $mine ) . ' plugin-related notices' );
$r['debug_log_plugin_lines'] = array_slice( $mine, 0, 8 );
$r['debug_log_total_lines']  = count( $all );
$r['debug_log_other_lines']  = array_slice( array_map( function ( $l ) {
	return substr( $l, 0, 300 );
}, array_diff( $all, $mine ) ), 0, 5 );

file_put_contents( "/results/phase_{$phase}.json", wp_json_encode( $r, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT ) );
echo 'probe ' . $phase . ' done';
