<?php
/**
 * Shown when a list has no posts.
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;
?>
<section class="no-results">
	<h1 class="entry-title"><?php esc_html_e( 'Nothing found', '__SLUG__' ); ?></h1>
	<p><?php esc_html_e( 'Nothing matched your search. Try different keywords.', '__SLUG__' ); ?></p>
	<?php get_search_form(); ?>
</section>
