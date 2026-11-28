<?php
/**
 * Title: Page not found
 * Slug: __SLUG__/not-found
 * Description: Message shown on the 404 template.
 * Inserter: no
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;
?>
<!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading"><?php echo esc_html__( 'Page not found', '__SLUG__' ); ?></h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p><?php echo esc_html__( 'Nothing matched your search. Try different keywords.', '__SLUG__' ); ?></p>
<!-- /wp:paragraph -->

<!-- wp:search {"showLabel":false} /-->
