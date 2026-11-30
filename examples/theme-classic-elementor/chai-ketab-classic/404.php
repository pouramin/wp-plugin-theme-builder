<?php
/**
 * The 404 page.
 *
 * @package ChaiKetabClassic
 */

defined( 'ABSPATH' ) || exit;

get_header();
?>

<?php if ( ! chai_ketab_classic_do_location( 'single' ) ) : ?>
	<div class="container">
		<h1 class="entry-title"><?php esc_html_e( 'Page not found', 'chai-ketab-classic' ); ?></h1>
		<p><?php esc_html_e( 'Nothing matched your search. Try different keywords.', 'chai-ketab-classic' ); ?></p>
		<?php get_search_form(); ?>
	</div>
<?php endif; ?>

<?php
get_footer();
