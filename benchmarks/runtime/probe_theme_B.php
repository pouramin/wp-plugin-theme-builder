<?php
/**
 * Runtime probe for scenario B (block theme). Runs INSIDE WordPress (Playground).
 * Uses only the public contract of benchmarks/scenarios/B-theme-persian-cafe.md.
 *
 * Input : /results/config.json  { slug, strings:[[ctx|null,msgid],...] }   and $PHASE (en|fa)
 * Output: /results/phase_<phase>.json
 */
error_reporting( E_ALL );
$cfg = json_decode( file_get_contents( '/results/config.json' ), true );
require '/wordpress/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/plugin.php';

$slug  = $cfg['slug'];
$phase = isset( $PHASE ) ? $PHASE : 'en';
$r     = array( 'phase' => $phase, 'php' => PHP_VERSION, 'wp' => get_bloginfo( 'version' ), 'locale' => determine_locale(), 'checks' => array() );

function chk( &$r, $id, $ok, $detail = '' ) {
	$r['checks'][ $id ] = array( 'pass' => (bool) $ok, 'detail' => $detail );
}
function safe_render( $content ) {
	try {
		return do_blocks( $content );
	} catch ( Throwable $e ) {
		return 'EXCEPTION ' . get_class( $e ) . ': ' . $e->getMessage();
	}
}

if ( 'en' === $phase ) {
	chk( $r, 'theme_active', get_stylesheet() === $slug, get_stylesheet() );
	chk( $r, 'is_block_theme', wp_is_block_theme() );

	$want = array( 'index', 'single', 'page', 'archive', 'search', '404' );
	$tpls = get_block_templates( array( 'slug__in' => $want ), 'wp_template' );
	$by   = array();
	foreach ( $tpls as $t ) {
		if ( 'theme' === $t->source || $t->theme === $slug ) {
			$by[ $t->slug ] = $t;
		}
	}
	chk( $r, 'six_templates_exist', 6 === count( array_intersect( $want, array_keys( $by ) ) ), implode( ',', array_keys( $by ) ) );

	$parts = get_block_templates( array( 'slug__in' => array( 'header', 'footer' ) ), 'wp_template_part' );
	chk( $r, 'header_footer_parts', 2 <= count( $parts ), count( $parts ) . ' parts' );

	$registry = WP_Block_Patterns_Registry::get_instance();
	$bad_refs = array();
	$all_ok   = true;
	foreach ( $by as $name => $t ) {
		$blocks = parse_blocks( $t->content );
		$walk   = function ( $bl ) use ( &$walk, &$bad_refs, &$all_ok, $registry ) {
			foreach ( $bl as $b ) {
				if ( 'core/freeform' === $b['blockName'] ) {
					$all_ok = false;
				}
				if ( 'core/pattern' === $b['blockName'] && ! $registry->is_registered( $b['attrs']['slug'] ?? '' ) ) {
					$bad_refs[] = $b['attrs']['slug'] ?? '?';
				}
				if ( ! empty( $b['innerBlocks'] ) ) {
					$walk( $b['innerBlocks'] );
				}
			}
		};
		$walk( $blocks );
	}
	chk( $r, 'templates_parse_no_freeform', $all_ok );
	chk( $r, 'templates_reference_real_patterns', ! $bad_refs, 'missing: ' . implode( ',', array_unique( $bad_refs ) ) );

	$rendered_ok = true;
	$why         = array();
	foreach ( $by as $name => $t ) {
		$html = safe_render( $t->content );
		if ( '' === trim( $html ) || false !== strpos( $html, 'EXCEPTION' ) ) {
			$rendered_ok = false;
			$why[]       = $name;
		}
	}
	chk( $r, 'templates_render', $rendered_ok, $why ? 'failed: ' . implode( ',', $why ) : '6 rendered' );

	foreach ( array( 'hero', 'menu', 'contact' ) as $p ) {
		chk( $r, "pattern_{$p}_registered", $registry->is_registered( "$slug/$p" ) );
	}
	$menu = $registry->is_registered( "$slug/menu" ) ? safe_render( $registry->get_registered( "$slug/menu" )['content'] ) : '';
	chk( $r, 'menu_has_four_prices', 4 <= preg_match_all( '/Toman|تومان/u', $menu ), (string) preg_match_all( '/Toman|تومان/u', $menu ) . ' prices' );
	$hero = $registry->is_registered( "$slug/hero" ) ? safe_render( $registry->get_registered( "$slug/hero" )['content'] ) : '';
	chk( $r, 'hero_has_h1_and_button', false !== stripos( $hero, '<h1' ) && false !== stripos( $hero, 'wp-block-button' ) );

	$pal = wp_get_global_settings( array( 'color', 'palette', 'theme' ) );
	chk( $r, 'warm_palette_defined', is_array( $pal ) && count( $pal ) >= 4, count( (array) $pal ) . ' colours' );

	// Only for themes that ship style variations / design-token output (styles/ folder).
	if ( is_dir( get_theme_file_path( 'styles' ) ) ) {
		$vars  = (array) WP_Theme_JSON_Resolver::get_style_variations();
		$dark  = null;
		foreach ( $vars as $v ) {
			if ( 'Dark' === ( $v['title'] ?? '' ) ) {
				$dark = $v;
			}
		}
		chk( $r, 'dark_variation_registered', null !== $dark, count( $vars ) . ' variations' );
		$dp = $dark['settings']['color']['palette']['theme'] ?? ( $dark['settings']['color']['palette'] ?? array() );
		$ds = array_column( (array) $dp, 'color', 'slug' );
		$ls = array_column( $pal, 'color', 'slug' );
		chk( $r, 'dark_palette_differs_from_light', isset( $ds['base'], $ls['base'] ) && $ds['base'] !== $ls['base'], 'light base ' . ( $ls['base'] ?? '?' ) . ' / dark base ' . ( $ds['base'] ?? '?' ) );
		$gs = wp_get_global_stylesheet();
		chk( $r, 'preset_css_variables_emitted', false !== strpos( $gs, '--wp--preset--color--link' ) && false !== strpos( $gs, '--wp--preset--color--on-primary' ), 'link and on-primary presets in the global stylesheet' );
		chk( $r, 'font_size_presets_emitted', false !== strpos( $gs, '--wp--preset--font-size--display' ), 'display size preset' );
	}

	// Does the front end load a font that ships with the theme, and nothing from third parties?
	ob_start();
	do_action( 'wp_head' );
	$head = ob_get_clean();
	chk( $r, 'font_face_declared_in_head', false !== strpos( $head, '@font-face' ), 'looks for @font-face in wp_head' );
	preg_match_all( '#https?://([a-z0-9.-]+)#i', $head, $m );
	$ext = array_values( array_diff( array_unique( $m[1] ), array( parse_url( home_url(), PHP_URL_HOST ), 'w.org', 'wordpress.org', 'www.w3.org', 'schemas.wp.org', 'api.w.org' ) ) );
	$ext = array_values( array_filter( $ext, function ( $h ) {
		return false !== strpos( $h, 'google' ) || false !== strpos( $h, 'gstatic' ) || false !== strpos( $h, 'cdn' );
	} ) );
	chk( $r, 'no_third_party_font_or_cdn_in_head', ! $ext, implode( ',', $ext ) );
}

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

	$registry = WP_Block_Patterns_Registry::get_instance();
	$titles   = array();
	foreach ( array( 'hero', 'menu', 'contact' ) as $p ) {
		if ( $registry->is_registered( "$slug/$p" ) ) {
			$titles[ $p ] = $registry->get_registered( "$slug/$p" )['title'];
		}
	}
	$r['pattern_titles_fa'] = $titles;
	chk( $r, 'pattern_titles_translated', 3 === count( $titles ) && ! array_intersect( array( 'Hero', 'Menu', 'Contact' ), array_values( $titles ) ), wp_json_encode( $titles, JSON_UNESCAPED_UNICODE ) );

	$pal   = (array) wp_get_global_settings( array( 'color', 'palette', 'theme' ) );
	$names = array_map( function ( $c ) {
		return $c['name'] ?? '';
	}, $pal );
	$r['palette_names_fa'] = $names;
	chk( $r, 'theme_json_color_names_translated', $names && ! array_intersect( array( 'Base', 'Contrast', 'Primary', 'Secondary' ), $names ), implode( ',', $names ) );

	if ( is_dir( get_theme_file_path( 'styles' ) ) ) {
		$vars   = (array) WP_Theme_JSON_Resolver::get_style_variations();
		$titles = array_column( $vars, 'title' );
		$r['variation_titles_fa'] = $titles;
		chk( $r, 'variation_title_translated', $titles && ! in_array( 'Dark', $titles, true ), implode( ',', $titles ) );
		$fs = (array) wp_get_global_settings( array( 'typography', 'fontSizes', 'theme' ) );
		$fn = array_map( function ( $f ) {
			return $f['name'] ?? '';
		}, $fs );
		$ascii = array_values( array_filter( $fn, function ( $n ) {
			return preg_match( '/^[ -~]+$/', $n );
		} ) );
		chk( $r, 'font_size_names_translated', $fn && ! $ascii, $ascii ? 'English: ' . implode( ',', $ascii ) : count( $fn ) . ' names' );
		$allc = array_filter( $names, function ( $n ) {
			return preg_match( '/^[ -~]+$/', $n );
		} );
		chk( $r, 'all_palette_names_translated', ! $allc, $allc ? 'English: ' . implode( ',', $allc ) : count( $names ) . ' names' );
	}

	$menu = $registry->is_registered( "$slug/menu" ) ? safe_render( $registry->get_registered( "$slug/menu" )['content'] ) : '';
	chk( $r, 'menu_shows_persian_prices', false !== strpos( $menu, '۴۵٬۰۰۰' ), 'expects ۴۵٬۰۰۰' );
	$r['is_rtl'] = is_rtl();
}

$log   = WP_CONTENT_DIR . '/debug.log';
$lines = file_exists( $log ) ? file( $log, FILE_IGNORE_NEW_LINES ) : array();
$mine  = array_values( array_filter( $lines, function ( $l ) use ( $slug ) {
	return false !== strpos( $l, $slug ) && preg_match( '/PHP (Warning|Notice|Deprecated|Fatal|Parse)|_doing_it_wrong|Notice:|Warning:|Deprecated:/i', $l );
} ) );
chk( $r, 'debug_log_clean_for_theme', ! $mine, count( $mine ) . ' theme-related notices' );
$r['debug_log_plugin_lines'] = array_slice( $mine, 0, 8 );
$r['debug_log_total_lines']  = count( array_filter( $lines, function ( $l ) {
	return preg_match( '/PHP (Warning|Notice|Deprecated|Fatal|Parse)|_doing_it_wrong/i', $l );
} ) );

file_put_contents( "/results/phase_{$phase}.json", wp_json_encode( $r, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT ) );
echo 'probe ' . $phase . ' done';
