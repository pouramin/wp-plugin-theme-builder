# Elementor addons, widgets and templates

Contents: 1 Addon skeleton · 2 Widget API · 3 Controls · 4 Assets · 5 RTL/Persian · 6 Elementor templates (JSON) and kits · 7 Pro, dynamic tags, skins · 8 Testing

Official docs: https://developers.elementor.com/docs (check them before using anything beyond this page; Elementor evolves, including its newer editor/atomic widgets). Start from `scripts/scaffold.py elementor-addon`.

## 1. Addon skeleton (what the scaffold does)

- Plugin header with `Requires Plugins: elementor` (WP 6.5+ dependency UI for wordpress.org plugins) **plus** a runtime guard: boot on the `elementor/loaded` action, and on `plugins_loaded` priority 20 show an admin notice if `did_action( 'elementor/loaded' )` is false or `ELEMENTOR_VERSION` is below your minimum. Never fatal.
- Register category: `elementor/elements/categories_registered` → `$elements_manager->add_category( 'slug', [ 'title' => ..., 'icon' => 'eicon-apps' ] )`.
- Register widgets: `elementor/widgets/register` → `$widgets_manager->register( new My_Widget() )`. Widget files extend Elementor classes, so `require_once` them inside that callback, not earlier.
- Register styles/scripts on `elementor/frontend/after_register_styles` / `after_register_scripts`; widgets declare them via `get_style_depends()` / `get_script_depends()` so they load only on pages that use the widget.

## 2. Widget class

```php
class My_Widget extends \Elementor\Widget_Base {
	public function get_name()       { return 'myp_hello'; }       // unique, prefixed
	public function get_title()      { return esc_html__( 'Hello box', 'slug' ); }
	public function get_icon()       { return 'eicon-info-box'; }   // Elementor icon font
	public function get_categories() { return array( 'slug' ); }
	public function get_keywords()   { return array( 'hello' ); }
	protected function register_controls() { /* controls */ }      // not the deprecated _register_controls
	protected function render()      { $s = $this->get_settings_for_display(); /* escape late */ }
	protected function content_template() { /* Underscore.js live preview: {{ settings.x }} auto-escapes */ }
}
```
- Use `add_render_attribute()` / `print_render_attribute_string()` for attributes so Elementor's inline-editing and responsive classes work.
- Inline editing for text: `$this->add_inline_editing_attributes( 'title', 'none' )` and `'dynamic' => [ 'active' => true ]` on the control.
- Everything printed from settings is escaped (`esc_html`, `esc_url`, `esc_attr`, `wp_kses_post`) - editors with limited roles can still enter markup.
- Keep widget markup semantic (headings, lists, buttons as `<button>`/`<a>`), and accessible.

## 3. Controls

Sections: `start_controls_section( id, [ 'label', 'tab' => Controls_Manager::TAB_CONTENT|TAB_STYLE|TAB_ADVANCED ] )` ... `end_controls_section()`.
Common types: TEXT, TEXTAREA, WYSIWYG, NUMBER, SELECT/SELECT2, SWITCHER, SLIDER, COLOR, URL, MEDIA, GALLERY, ICONS, CHOOSE, DIMENSIONS, REPEATER, HEADING, DIVIDER, POPOVER_TOGGLE.
- `add_responsive_control()` creates desktop/tablet/mobile variants. `add_group_control( Group_Control_Typography::get_type(), [...] )` (also Border, Box_Shadow, Background, Text_Shadow, Image_Size).
- Styling controls write CSS through `selectors` with `{{WRAPPER}}` and `{{VALUE}}`; this keeps styles scoped to the widget instance. Prefer them to inline `style=""`.
- `condition` / `conditions` show controls conditionally; `separator`, `classes`, `description` improve UX.
- Every `label`, `description`, option title: `esc_html__( ..., 'slug' )`.

## 4. Assets

Put CSS/JS under `assets/`. JS init pattern: `jQuery( window ).on( 'elementor/frontend/init', () => elementorFrontend.hooks.addAction( 'frontend/element_ready/myp_hello.default', handler ) );`. Declare `wp_register_script` dependency `jquery` and `elementor-frontend` as needed. Don't enqueue globally.

## 5. RTL / Persian

- Elementor applies `body.rtl`; Elementor's own widgets mirror automatically. Write widget CSS with logical properties so no RTL file is needed.
- For alignment controls use logical values (`start`/`end`) with `'classes' => 'elementor-control-start-end'` (as in the scaffold); verify icon direction in the Persian editor. If you must use `left/right`, prefix selectors: `body:not(.rtl) {{WRAPPER}} .x { ... }` and `body.rtl {{WRAPPER}} .x { ... }`.
- Typography controls: let users pick the Persian font from the site's global fonts; do not hard-code Latin-only fonts. Add a `font-family` fallback in default CSS under `:lang(fa)`.
- Slider/carousel widgets: pass `rtl: is_rtl()` / `dir` to Swiper/Slick/etc.
- Panel strings in `.po` are loaded in the Elementor editor because they are PHP `esc_html__` calls; JS strings need the usual `wp_set_script_translations`.

## 6. Elementor templates (importable JSON) and kits

A page/section template is a JSON file imported through Elementor → Templates → Import:
```json
{
  "version": "0.4",
  "title": "Hero section",
  "type": "section",
  "content": [
    { "id": "a1b2c3d", "elType": "container", "settings": { "content_width": "boxed", "flex_direction": "column" },
      "elements": [
        { "id": "e4f5a6b", "elType": "widget", "widgetType": "heading", "settings": { "title": "Welcome", "header_size": "h1", "align": "center" }, "elements": [] },
        { "id": "c7d8e9f", "elType": "widget", "widgetType": "button", "settings": { "text": "Read more", "link": { "url": "#" } }, "elements": [] }
      ], "isInner": false }
  ],
  "page_settings": []
}
```
Rules: unique 7-character hex `id`s per element; `elType` is `container` (Flexbox container, default in current Elementor) or legacy `section` → `column` → `widget`; `widgetType` must be an installed widget's name; settings keys must match each widget's control IDs (read the widget's `register_controls`, or export a real template from Elementor and copy its structure). **Hand-written JSON cannot be validated without Elementor**, so generate from an exported example when possible and tell the user to import and eyeball it. For Persian templates: write the content in Persian, no hard-coded `left/right` in settings (use `start`/`end` or let the direction decide), choose Vazirmatn via Global Fonts.

Template Kits (a zip with `manifest.json`, `templates/*.json`, preview images) follow Elementor's/Envato's kit format; read the current kit spec before building one. Images in templates should be relative to a documented import step or placeholders (don't hotlink).

Programmatic template creation inside a plugin: register as an Elementor library post (`elementor_library`) by importing the JSON with the Templates Manager API of the installed Elementor version; read its source/docs first as the method signatures change.

**Not an addon: an Elementor-ready *theme*.** If the user wants a theme that Elementor's Theme Builder (Pro) can take over for header, footer, single, archive and 404 layouts, that is a classic theme with registered locations, not a widget addon: `scaffold.py classic-theme` and `classic-and-child-themes.md` section 3.

## 7. Pro, dynamic tags, skins

Don't require Elementor Pro unless the user does; check `defined( 'ELEMENTOR_PRO_VERSION' )` and degrade gracefully. Dynamic tags: extend `\Elementor\Core\DynamicTags\Tag` and register on `elementor/dynamic_tags/register`. Skins extend `Skin_Base`. Theme Builder locations/conditions belong to Pro. Never bundle Pro code or copy proprietary assets.

## 8. Testing

Activate Elementor + addon on a test site, add the widget in the editor (live preview via `content_template` matches front-end), switch device modes, change every control, test with Persian text in an RTL site, check the browser console, and run with `WP_DEBUG` on. If Elementor is not installable in your environment, say the widget was statically checked only.
