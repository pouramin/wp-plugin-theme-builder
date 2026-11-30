<?php
/**
 * Shown when a list has no posts.
 *
 * @package ChaiKetabClassic
 */

defined( 'ABSPATH' ) || exit;
?>
<section class="no-results">
	<h1 class="entry-title"><?php esc_html_e( 'Nothing found', 'chai-ketab-classic' ); ?></h1>
	<p><?php esc_html_e( 'Nothing matched your search. Try different keywords.', 'chai-ketab-classic' ); ?></p>
	<?php get_search_form(); ?>
</section>
