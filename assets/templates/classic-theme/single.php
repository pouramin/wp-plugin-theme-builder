<?php
/**
 * A single post.
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;

get_header();
?>

<?php if ( ! __PREFIX___do_location( 'single' ) ) : ?>
	<div class="container layout">
		<div class="primary">
			<?php
			while ( have_posts() ) :
				the_post();
				get_template_part( 'template-parts/content', get_post_type() );
				the_post_navigation();

				if ( comments_open() || get_comments_number() ) {
					comments_template();
				}
			endwhile;
			?>
		</div>
		<?php get_sidebar(); ?>
	</div>
<?php endif; ?>

<?php
get_footer();
