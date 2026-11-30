<?php
/**
 * Search results.
 *
 * @package ChaiKetabClassic
 */

defined( 'ABSPATH' ) || exit;

get_header();
?>

<?php if ( ! chai_ketab_classic_do_location( 'archive' ) ) : ?>
	<div class="container layout">
		<div class="primary">
			<header class="page-header">
				<h1 class="entry-title">
					<?php
					printf(
						/* translators: %s: the visitor's search query */
						esc_html__( 'Search results for: %s', 'chai-ketab-classic' ),
						esc_html( get_search_query( false ) )
					);
					?>
				</h1>
			</header>

			<?php if ( have_posts() ) : ?>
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
