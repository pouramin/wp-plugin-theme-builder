<?php
/**
 * The sidebar. Prints nothing when it has no widgets, so no empty column is reserved.
 *
 * @package ChaiKetabClassic
 */

defined( 'ABSPATH' ) || exit;

if ( ! is_active_sidebar( 'sidebar-1' ) ) {
	return;
}
?>
<aside class="sidebar" aria-label="<?php esc_attr_e( 'Sidebar', 'chai-ketab-classic' ); ?>">
	<?php dynamic_sidebar( 'sidebar-1' ); ?>
</aside>
