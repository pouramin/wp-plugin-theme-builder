<?php
/**
 * Header: <head>, skip link, then Elementor's header location or the theme's own header.
 *
 * @package ChaiKetabClassic
 */

defined( 'ABSPATH' ) || exit;
?>
<!DOCTYPE html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="skip-link screen-reader-text" href="#content"><?php esc_html_e( 'Skip to content', 'chai-ketab-classic' ); ?></a>

<?php if ( ! chai_ketab_classic_do_location( 'header' ) ) : ?>
	<header class="site-header">
		<div class="container site-header__inner">
			<div class="site-branding">
				<?php if ( has_custom_logo() ) : ?>
					<?php the_custom_logo(); ?>
				<?php else : ?>
					<a class="site-title" href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home"><?php echo esc_html( get_bloginfo( 'name' ) ); ?></a>
				<?php endif; ?>
			</div>
			<?php if ( has_nav_menu( 'primary' ) ) : ?>
				<nav class="primary-nav" aria-label="<?php esc_attr_e( 'Primary menu', 'chai-ketab-classic' ); ?>">
					<?php
					wp_nav_menu(
						array(
							'theme_location' => 'primary',
							'container'      => false,
							'menu_class'     => 'menu',
							'depth'          => 2,
						)
					);
					?>
				</nav>
			<?php endif; ?>
		</div>
	</header>
<?php endif; ?>

<main id="content" class="site-main">
