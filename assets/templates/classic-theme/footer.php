<?php
/**
 * Footer: closes <main>, then Elementor's footer location or the theme's own footer.
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;
?>
</main>

<?php if ( ! __PREFIX___do_location( 'footer' ) ) : ?>
	<footer class="site-footer">
		<div class="container">
			<?php if ( has_nav_menu( 'footer' ) ) : ?>
				<nav class="footer-nav" aria-label="<?php esc_attr_e( 'Footer menu', '__SLUG__' ); ?>">
					<?php
					wp_nav_menu(
						array(
							'theme_location' => 'footer',
							'container'      => false,
							'menu_class'     => 'menu',
							'depth'          => 1,
						)
					);
					?>
				</nav>
			<?php endif; ?>
			<p class="site-info">
				<?php
				printf(
					/* translators: 1: year, 2: site name */
					esc_html__( '© %1$s %2$s. All rights reserved.', '__SLUG__' ),
					esc_html( wp_date( 'Y' ) ),
					esc_html( get_bloginfo( 'name' ) )
				);
				?>
			</p>
		</div>
	</footer>
<?php endif; ?>

<?php wp_footer(); ?>
</body>
</html>
