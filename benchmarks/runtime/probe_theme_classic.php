<?php
/**
 * Runtime probe for a CLASSIC (PHP template) theme or a child of one. Runs INSIDE WordPress (Playground).
 *
 * Input : /results/config.json  { slug, parent|null, elementor:bool, strings:[[ctx|null,msgid],...] }  and $PHASE
 * Output: /results/phase_<phase>.json
 *
 * Phases (each is its own WordPress request, because header.php is loaded with require_once and a second view in
 * the same request would silently skip it):
 *   setup                       activation checks + sample content
 *   home single page category search search0 notfound xss      one template view each
 *   canvas                      Elementor's Canvas page template picked for a page (only with Elementor active)
 *   fa                          site language fa_IR: runtime translation and Persian output
 *
 * A view is rendered by pointing the main query at it and including the template WordPress would pick, falling
 * back the way template-loader.php does (category -> archive -> index).
 */
error_reporting( E_ALL );
$cfg = json_decode( file_get_contents( '/results/config.json' ), true );
require '/wordpress/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/plugin.php';
require_once ABSPATH . 'wp-admin/includes/taxonomy.php';
require_once ABSPATH . 'wp-admin/includes/nav-menu.php';

$slug   = $cfg['slug'];
$parent = $cfg['parent'] ?? null;
$phase  = isset( $PHASE ) ? $PHASE : 'setup';
$r      = array( 'phase' => $phase, 'php' => PHP_VERSION, 'wp' => get_bloginfo( 'version' ), 'locale' => determine_locale(), 'checks' => array() );

function chk( &$r, $id, $ok, $detail = '' ) {
	$r['checks'][ $id ] = array( 'pass' => (bool) $ok, 'detail' => $detail );
}

function find_post( $title, $type = 'any' ) {
	$p = get_posts( array( 'title' => $title, 'post_type' => $type, 'numberposts' => 1, 'post_status' => 'any' ) );
	return $p ? (int) $p[0]->ID : 0;
}

/** Render one view with the template WordPress would pick. */
function view( $args, $getter, $set404 = false ) {
	global $wp_query, $wp_the_query;
	$wp_the_query = new WP_Query( $args );
	$wp_query     = $wp_the_query;
	if ( $set404 ) {
		$wp_query->set_404();
	}
	$tpl = $getter();
	if ( ! $tpl && 'get_home_template' !== $getter ) {
		$tpl = get_archive_template();
	}
	if ( ! $tpl ) {
		$tpl = get_index_template();
	}
	try {
		ob_start();
		include $tpl;
		return array( 'html' => ob_get_clean(), 'tpl' => basename( $tpl ) );
	} catch ( Throwable $e ) {
		ob_end_clean();
		return array( 'html' => 'EXCEPTION ' . get_class( $e ) . ': ' . $e->getMessage(), 'tpl' => basename( $tpl ) );
	}
}

function renders( &$r, $name, $v ) {
	$h  = $v['html'];
	$ok = strlen( $h ) > 500 && false !== strpos( $h, '<main id="content"' ) && false !== strpos( $h, '</html>' ) && false === strpos( $h, 'EXCEPTION' );
	chk( $r, "{$name}_renders", $ok, $v['tpl'] . ', ' . strlen( $h ) . ' bytes' );
}

function one_h1( &$r, $name, $v ) {
	chk( $r, "{$name}_has_exactly_one_h1", 1 === substr_count( $v['html'], '<h1' ), substr_count( $v['html'], '<h1' ) . ' <h1> elements' );
}

// ---------------------------------------------------------------------------------- setup
if ( 'setup' === $phase ) {
	chk( $r, 'theme_active', get_stylesheet() === $slug, get_stylesheet() );
	chk( $r, 'is_classic_not_block', ! wp_is_block_theme() );
	if ( $parent ) {
		chk( $r, 'child_template_is_parent', get_template() === $parent, get_template() );
	}
	if ( ! empty( $cfg['elementor'] ) ) {
		chk( $r, 'elementor_active_during_test', class_exists( '\\Elementor\\Plugin' ), defined( 'ELEMENTOR_VERSION' ) ? 'Elementor ' . ELEMENTOR_VERSION : 'not loaded' );
		chk( $r, 'no_elementor_pro_so_fallbacks_are_used', ! function_exists( 'elementor_theme_do_location' ), 'Elementor Pro is not installable here: the Theme Builder location path is NOT exercised' );
	}
	// Persian digits by font (scaffold --digits fa): every FD face the stylesheet references must exist on disk, and the
	// font must be scoped to Persian pages. (Passes trivially for a theme without FD.) This checks the wiring, not how it looks.
	$css_file = get_template_directory() . '/style.css';
	$css_text = file_exists( $css_file ) ? file_get_contents( $css_file ) : '';
	preg_match_all( '#assets/fonts/(Vazirmatn-FD-[A-Za-z]+\.woff2)#', $css_text, $fd_m );
	$fd_files = array_values( array_unique( $fd_m[1] ) );
	$fd_miss  = array_values( array_filter( $fd_files, function ( $f ) {
		return ! file_exists( get_template_directory() . '/assets/fonts/' . $f );
	} ) );
	chk( $r, 'digits_font_files_exist', ! $fd_miss, $fd_files ? count( $fd_files ) . ' FD faces referenced' . ( $fd_miss ? '; missing: ' . implode( ',', $fd_miss ) : ', all present' ) : 'theme does not use FD' );
	chk( $r, 'digits_font_scoped_to_persian_pages', ! $fd_files || false !== strpos( $css_text, 'html:lang(fa)' ), 'html:lang(fa) rule' );

	wp_set_current_user( 1 );
	$cat  = wp_insert_term( 'News', 'category' );
	$cid  = is_array( $cat ) ? (int) $cat['term_id'] : 0;
	$p1   = wp_insert_post( array( 'post_title' => 'First post', 'post_content' => 'Hello world', 'post_status' => 'publish', 'post_category' => array( $cid ) ) );
	wp_insert_post( array( 'post_title' => '<script>alert(1)</script>Danger', 'post_content' => 'Body', 'post_status' => 'publish', 'post_category' => array( $cid ) ) );
	wp_insert_post( array( 'post_title' => 'About us', 'post_content' => 'About text', 'post_type' => 'page', 'post_status' => 'publish' ) );
	wp_insert_comment( array( 'comment_post_ID' => $p1, 'comment_author' => 'Sara', 'comment_content' => 'Nice one', 'comment_approved' => 1 ) );
	$menu = wp_create_nav_menu( 'Main' );
	wp_update_nav_menu_item( $menu, 0, array( 'menu-item-title' => 'Contact-Menu-Item', 'menu-item-url' => home_url( '/contact' ), 'menu-item-status' => 'publish' ) );
	set_theme_mod( 'nav_menu_locations', array( 'primary' => $menu ) );
	chk( $r, 'sample_content_created', $cid > 0 && $p1 > 0, "category $cid, first post $p1" );
}

// ---------------------------------------------------------------------------------- views
if ( 'home' === $phase ) {
	$v = view( array(), 'get_home_template' );
	$h = $v['html'];
	renders( $r, 'home', $v );
	chk( $r, 'skip_link_and_main_landmark', false !== strpos( $h, 'skip-link' ) && false !== strpos( $h, '<main id="content"' ) );
	chk( $r, 'html_lang_attribute_present', 1 === preg_match( '/<html[^>]*\\blang="[a-zA-Z-]+"/', $h ) );
	chk( $r, 'viewport_meta_present', false !== strpos( $h, 'name="viewport"' ) );
	chk( $r, 'primary_menu_printed', false !== strpos( $h, 'Contact-Menu-Item' ) );
	chk( $r, 'theme_stylesheet_linked', false !== strpos( $h, "/themes/$slug/style.css" ) );
	chk( $r, 'wp_head_ran_and_printed_styles', 1 === preg_match( '/<link[^>]+rel=[\'"]stylesheet[\'"]/', $h ) );
	chk( $r, 'footer_copyright_printed', false !== strpos( $h, 'All rights reserved' ) );
	if ( $parent ) {
		$pp = strpos( $h, "/themes/$parent/style.css" );
		$cp = strpos( $h, "/themes/$slug/style.css" );
		chk( $r, 'parent_style_loaded_before_child_style', false !== $pp && false !== $cp && $pp < $cp, "parent at $pp, child at $cp" );
		chk( $r, 'parent_style_loaded_once', 1 === substr_count( $h, "/themes/$parent/style.css" ), substr_count( $h, "/themes/$parent/style.css" ) . ' links' );
	}
}
if ( 'single' === $phase ) {
	$v = view( array( 'p' => find_post( 'First post', 'post' ) ), 'get_single_template' );
	renders( $r, 'single', $v );
	one_h1( $r, 'single', $v );
	chk( $r, 'comments_render', false !== strpos( $v['html'], 'Nice one' ) && false !== strpos( $v['html'], '1 comment' ), 'comment text and the singular count' );
}
if ( 'page' === $phase ) {
	$v = view( array( 'page_id' => find_post( 'About us', 'page' ) ), 'get_page_template' );
	renders( $r, 'page', $v );
	one_h1( $r, 'page', $v );
	chk( $r, 'page_shows_its_content', false !== strpos( $v['html'], 'About text' ) );
}
if ( 'category' === $phase ) {
	$t = get_term_by( 'name', 'News', 'category' );
	$v = view( array( 'cat' => $t ? $t->term_id : 0 ), 'get_category_template' );
	renders( $r, 'category', $v );
	one_h1( $r, 'category', $v );
	chk( $r, 'category_lists_both_posts', false !== strpos( $v['html'], 'First post' ) && false !== strpos( $v['html'], 'Danger' ) );
}
if ( 'search' === $phase ) {
	$v = view( array( 's' => 'First' ), 'get_search_template' );
	renders( $r, 'search', $v );
	one_h1( $r, 'search', $v );
	chk( $r, 'search_finds_the_post', false !== strpos( $v['html'], 'First post' ) );
}
if ( 'search0' === $phase ) {
	$v = view( array( 's' => 'zzzznothing' ), 'get_search_template' );
	renders( $r, 'search_empty', $v );
	chk( $r, 'search_no_results_message', false !== strpos( $v['html'], 'Nothing found' ) );
}
if ( 'notfound' === $phase ) {
	$v = view( array( 'p' => 999999 ), 'get_404_template', true );
	renders( $r, 'notfound', $v );
	one_h1( $r, 'notfound', $v );
	chk( $r, 'notfound_message', false !== strpos( $v['html'], 'Page not found' ) );
}
if ( 'xss' === $phase ) {
	// Visitor-controlled input is the real injection surface of a theme: the search query is echoed on the results page.
	// (Post titles are not tested: the_title() prints them as stored, which is WordPress's own convention; WordPress
	// runs kses on titles at save time for every user without the unfiltered_html capability.)
	$q  = '<script>alert(1)</script>';
	$v  = view( array( 's' => $q ), 'get_search_template' );
	renders( $r, 'search_with_script_in_query', $v );
	// Only the results heading is inspected: the seeded sample post also matches this query and lists its own title.
	preg_match( '#<h1[^>]*>(.*?)</h1>#s', $v['html'], $m );
	$h1 = $m[1] ?? '';
	chk(
		$r,
		'search_query_is_escaped',
		false === strpos( $h1, '<script' ) && false !== strpos( $h1, '&lt;script&gt;alert(1)' ),
		'results heading: ' . substr( trim( $h1 ), 0, 120 )
	);
}
if ( 'canvas' === $phase ) {
	$pid = find_post( 'About us', 'page' );
	update_post_meta( $pid, '_wp_page_template', 'elementor_canvas' );
	update_post_meta( $pid, '_elementor_edit_mode', 'builder' );
	global $wp_query, $wp_the_query;
	$wp_the_query = new WP_Query( array( 'page_id' => $pid ) );
	$wp_query     = $wp_the_query;
	$wp_query->the_post();
	$picked = apply_filters( 'template_include', get_page_template() );
	chk( $r, 'elementor_canvas_template_is_picked_for_the_page', 'canvas.php' === basename( (string) $picked ), basename( (string) $picked ) );
}

// ---------------------------------------------------------------------------------- fa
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
	chk( $r, 'runtime_translation_100pct', 0 === $total || $ok === $total, 0 === $total ? 'no strings of its own (a child theme inherits its parent\'s)' : "$ok/$total strings return Persian at runtime" );

	$v = view( array( 'p' => find_post( 'First post', 'post' ) ), 'get_single_template' );
	$h = $v['html'];
	chk( $r, 'html_lang_is_fa_IR', false !== strpos( $h, 'lang="fa-IR"' ), 'language_attributes() follows the locale' );
	chk( $r, 'skip_link_is_persian', false !== strpos( $h, 'پرش به محتوا' ) );
	chk( $r, 'footer_copyright_is_persian', false !== strpos( $h, 'تمامی حقوق محفوظ است' ) );
	chk( $r, 'plural_comment_count_is_persian', false !== strpos( $h, 'دیدگاه' ) );
}

// ---------------------------------------------------------------------------------- debug log
$log   = WP_CONTENT_DIR . '/debug.log';
$lines = file_exists( $log ) ? file( $log, FILE_IGNORE_NEW_LINES ) : array();
$mine  = array_values( array_filter( $lines, function ( $l ) use ( $slug ) {
	return false !== strpos( $l, "themes/$slug" ) && preg_match( '/PHP (Warning|Notice|Deprecated|Fatal|Parse)|_doing_it_wrong|Notice:|Warning:|Deprecated:/i', $l );
} ) );
$all   = array_values( array_filter( $lines, function ( $l ) {
	return preg_match( '/PHP (Warning|Notice|Deprecated|Fatal|Parse)|_doing_it_wrong/i', $l );
} ) );
chk( $r, "debug_log_clean_for_theme_after_{$phase}", ! $mine, count( $mine ) . ' theme-related notices' );
$r['debug_log_plugin_lines'] = array_slice( $mine, 0, 8 );
$r['debug_log_total_lines']  = count( $all );
$r['debug_log_other_lines']  = array_slice( array_map( function ( $l ) {
	return substr( $l, 0, 300 );
}, array_diff( $all, $mine ) ), 0, 5 );

file_put_contents( "/results/phase_{$phase}.json", wp_json_encode( $r, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT ) );
echo 'probe ' . $phase . ' done';
