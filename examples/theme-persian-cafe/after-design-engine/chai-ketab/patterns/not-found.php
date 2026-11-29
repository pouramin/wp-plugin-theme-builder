<?php
/**
 * Title: Page not found
 * Slug: chai-ketab/not-found
 * Description: Message shown on the 404 template.
 * Inserter: no
 *
 * @package ChaiKetab
 */

defined( 'ABSPATH' ) || exit;
?>
<!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading"><?php echo esc_html__( 'Page not found', 'chai-ketab' ); ?></h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p><?php echo esc_html__( 'Nothing matched your search. Try different keywords.', 'chai-ketab' ); ?></p>
<!-- /wp:paragraph -->

<!-- wp:search {"showLabel":false} /-->
