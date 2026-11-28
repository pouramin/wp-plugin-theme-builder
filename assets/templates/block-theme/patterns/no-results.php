<?php
/**
 * Title: No results
 * Slug: __SLUG__/no-results
 * Description: Message shown when a query returns no posts.
 * Inserter: no
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;
?>
<!-- wp:paragraph -->
<p><?php echo esc_html__( 'Nothing matched your search. Try different keywords.', '__SLUG__' ); ?></p>
<!-- /wp:paragraph -->
