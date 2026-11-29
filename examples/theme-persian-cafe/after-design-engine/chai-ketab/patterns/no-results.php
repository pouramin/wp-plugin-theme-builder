<?php
/**
 * Title: No results
 * Slug: chai-ketab/no-results
 * Description: Message shown when a query returns no posts.
 * Inserter: no
 *
 * @package ChaiKetab
 */

defined( 'ABSPATH' ) || exit;
?>
<!-- wp:paragraph -->
<p><?php echo esc_html__( 'Nothing matched your search. Try different keywords.', 'chai-ketab' ); ?></p>
<!-- /wp:paragraph -->
