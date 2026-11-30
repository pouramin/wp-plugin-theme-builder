<?php
/**
 * The 404 page.
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;

get_header();
?>

<?php if ( ! __PREFIX___do_location( 'single' ) ) : ?>
	<div class="container">
		<h1 class="entry-title"><?php esc_html_e( 'Page not found', '__SLUG__' ); ?></h1>
		<p><?php esc_html_e( 'Nothing matched your search. Try different keywords.', '__SLUG__' ); ?></p>
		<?php get_search_form(); ?>
	</div>
<?php endif; ?>

<?php
get_footer();
