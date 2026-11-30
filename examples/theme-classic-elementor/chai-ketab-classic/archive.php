<?php
/**
 * Category, tag, author, date and other archives.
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
				<header class="page-header">
					<?php
					the_archive_title( '<h1 class="entry-title">', '</h1>' );
					the_archive_description( '<div class="archive-description">', '</div>' );
					?>
				</header>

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
