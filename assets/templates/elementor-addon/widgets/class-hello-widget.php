<?php
/**
 * Example Elementor widget: title + description box.
 *
 * @package __NS__
 */

namespace __NS__\Widgets;

use Elementor\Controls_Manager;
use Elementor\Group_Control_Typography;
use Elementor\Widget_Base;

defined( 'ABSPATH' ) || exit;

/**
 * Hello box widget.
 */
class Hello_Widget extends Widget_Base {

	/**
	 * Unique machine name.
	 *
	 * @return string
	 */
	public function get_name() {
		return '__PREFIX___hello';
	}

	/**
	 * Name shown in the panel (translatable).
	 *
	 * @return string
	 */
	public function get_title() {
		return esc_html__( 'Hello box', '__SLUG__' );
	}

	/**
	 * Panel icon (Elementor icon font).
	 *
	 * @return string
	 */
	public function get_icon() {
		return 'eicon-info-box';
	}

	/**
	 * Panel category registered in Plugin::register_category().
	 *
	 * @return string[]
	 */
	public function get_categories() {
		return array( '__SLUG__' );
	}

	/**
	 * Search keywords in the panel.
	 *
	 * @return string[]
	 */
	public function get_keywords() {
		return array( 'hello', 'box', 'greeting' );
	}

	/**
	 * Styles to load with this widget.
	 *
	 * @return string[]
	 */
	public function get_style_depends() {
		return array( '__SLUG__-hello' );
	}

	/**
	 * Panel controls.
	 *
	 * @return void
	 */
	protected function register_controls() {
		$this->start_controls_section(
			'content_section',
			array(
				'label' => esc_html__( 'Content', '__SLUG__' ),
				'tab'   => Controls_Manager::TAB_CONTENT,
			)
		);

		$this->add_control(
			'title',
			array(
				'label'       => esc_html__( 'Title', '__SLUG__' ),
				'type'        => Controls_Manager::TEXT,
				'default'     => esc_html__( 'Hello, world!', '__SLUG__' ),
				'label_block' => true,
				'dynamic'     => array( 'active' => true ),
			)
		);

		$this->add_control(
			'description',
			array(
				'label'   => esc_html__( 'Description', '__SLUG__' ),
				'type'    => Controls_Manager::TEXTAREA,
				'rows'    => 4,
				'default' => '',
			)
		);

		$this->end_controls_section();

		$this->start_controls_section(
			'style_section',
			array(
				'label' => esc_html__( 'Style', '__SLUG__' ),
				'tab'   => Controls_Manager::TAB_STYLE,
			)
		);

		// start/center/end are logical values, so they follow the page direction (LTR or RTL).
		$this->add_responsive_control(
			'align',
			array(
				'label'     => esc_html__( 'Alignment', '__SLUG__' ),
				'type'      => Controls_Manager::CHOOSE,
				'classes'   => 'elementor-control-start-end',
				'options'   => array(
					'start'  => array(
						'title' => esc_html__( 'Start', '__SLUG__' ),
						'icon'  => 'eicon-text-align-left',
					),
					'center' => array(
						'title' => esc_html__( 'Center', '__SLUG__' ),
						'icon'  => 'eicon-text-align-center',
					),
					'end'    => array(
						'title' => esc_html__( 'End', '__SLUG__' ),
						'icon'  => 'eicon-text-align-right',
					),
				),
				'default'   => 'start',
				'selectors' => array(
					'{{WRAPPER}} .__SLUG__-hello' => 'text-align: {{VALUE}};',
				),
			)
		);

		$this->add_control(
			'title_color',
			array(
				'label'     => esc_html__( 'Title color', '__SLUG__' ),
				'type'      => Controls_Manager::COLOR,
				'selectors' => array(
					'{{WRAPPER}} .__SLUG__-hello__title' => 'color: {{VALUE}};',
				),
			)
		);

		$this->add_group_control(
			Group_Control_Typography::get_type(),
			array(
				'name'     => 'title_typography',
				'label'    => esc_html__( 'Title typography', '__SLUG__' ),
				'selector' => '{{WRAPPER}} .__SLUG__-hello__title',
			)
		);

		$this->end_controls_section();
	}

	/**
	 * Front-end output. Escape every setting at the point of output.
	 *
	 * @return void
	 */
	protected function render() {
		$settings = $this->get_settings_for_display();

		$this->add_render_attribute( 'wrapper', 'class', '__SLUG__-hello' );
		$this->add_render_attribute( 'title', 'class', '__SLUG__-hello__title' );
		?>
		<div <?php $this->print_render_attribute_string( 'wrapper' ); ?>>
			<h3 <?php $this->print_render_attribute_string( 'title' ); ?>><?php echo esc_html( $settings['title'] ); ?></h3>
			<?php if ( ! empty( $settings['description'] ) ) : ?>
				<p class="__SLUG__-hello__text"><?php echo nl2br( esc_html( $settings['description'] ) ); ?></p>
			<?php endif; ?>
		</div>
		<?php
	}

	/**
	 * Live preview template for the editor (Underscore.js; {{ }} auto-escapes).
	 *
	 * @return void
	 */
	protected function content_template() {
		?>
		<div class="__SLUG__-hello">
			<h3 class="__SLUG__-hello__title">{{ settings.title }}</h3>
			<# if ( settings.description ) { #>
				<p class="__SLUG__-hello__text">{{ settings.description }}</p>
			<# } #>
		</div>
		<?php
	}
}
