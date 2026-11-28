<?php
/**
 * Title: Page not found
 * Slug: chai-ketab/not-found
 * Description: Shown on the 404 page.
 * Inserter: no
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
?>
<!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading"><?php esc_html_e( 'Page not found', 'chai-ketab' ); ?></h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p><?php esc_html_e( 'Nothing matched your search. Try different keywords.', 'chai-ketab' ); ?></p>
<!-- /wp:paragraph -->

<!-- wp:search {"showLabel":false} /-->
