<?php
/**
 * Fallback template: the blog index. Also used for any view without a more specific template.
 *
 * @package ChaiKetabClassic
 */

defined( 'ABSPATH' ) || exit;

get_header();
?>

<?php if ( ! chai_ketab_classic_do_location( 'archive' ) ) : ?>
	<div class="container layout">
		<div class="primary">
			<?php if ( have_posts() ) : ?>
				<?php if ( is_home() && ! is_front_page() ) : ?>
					<h1 class="entry-title"><?php single_post_title(); ?></h1>
				<?php endif; ?>

				<?php
				while ( have_posts() ) :
					the_post();
					get_template_part( 'template-parts/content', get_post_type() );
				endwhile;

				the_posts_pagination();
				?>
			<?php else : ?>
				<?php get_template_part( 'template-parts/content', 'none' ); ?>
			<?php endif; ?>
		</div>
		<?php get_sidebar(); ?>
	</div>
<?php endif; ?>

<?php
get_footer();
