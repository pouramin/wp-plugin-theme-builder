<?php
/**
 * Title: Hero
 * Slug: chai-ketab/hero
 * Description: A welcome section for the cafe with a call-to-action button.
 * Categories: featured
 * Keywords: hero, banner, welcome
 *
 * @package ChaiKetab
 */

defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"align":"full","layout":{"type":"constrained"}} -->
<div class="wp-block-group alignfull"><!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading"><?php echo esc_html__( 'Tea, books and slow afternoons', 'chai-ketab' ); ?></h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p><?php echo esc_html__( 'Pull up a chair, pour a glass of tea and lose yourself in a good book.', 'chai-ketab' ); ?></p>
<!-- /wp:paragraph -->

<!-- wp:buttons -->
<div class="wp-block-buttons"><!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button"><?php echo esc_html__( 'See the menu', 'chai-ketab' ); ?></a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons --></div>
<!-- /wp:group -->
