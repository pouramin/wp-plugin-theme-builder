<?php
/**
 * A static page.
 *
 * @package __NS__
 */

defined( 'ABSPATH' ) || exit;

get_header();
?>

<?php if ( ! __PREFIX___do_location( 'single' ) ) : ?>
	<div class="container">
		<?php
		while ( have_posts() ) :
			the_post();
			get_template_part( 'template-parts/content' );

			if ( comments_open() || get_comments_number() ) {
				comments_template();
			}
		endwhile;
		?>
	</div>
<?php endif; ?>

<?php
get_footer();
