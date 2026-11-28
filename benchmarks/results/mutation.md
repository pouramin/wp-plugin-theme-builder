# Checker mutation test

One defect injected at a time into a clean scaffold. The skill's own checker (`scripts/check_project.py`) caught **16 of 31**; the independent grader (`benchmarks/grade.py`) caught **25 of 31**; together **26 of 31**.

| ID | SKILL.md rule | Injected defect | Skill checker | Independent grader | What the skill checker said (new findings) |
|---|---|---|---|---|---|
| M01 | 2 | PHP file with class but no ABSPATH guard | caught | caught | ERROR: includes/class-shortcode.php: no `defined( 'ABSPATH' ) // exit;` guard: file can be executed directly |
| M02 | 7 | i18n call uses a foreign text domain | caught | caught | WARN: includes/class-shortcode.php: __() uses domain 'some-other-plugin', expected 'mut-demo' |
| M03 | 7 | i18n call uses a variable text domain | caught | caught | ERROR: includes/class-shortcode.php: __() text domain must be a string literal (tools cannot extract variables) |
| M04 | 3 | echo $variable without escaping | caught | caught | WARN: includes/class-shortcode.php: echo of a variable without late escaping (esc_html/esc_attr/esc_url/wp_kses_post) |
| M05 | 3 | echo of a function result without escaping | **missed** | caught | nothing new |
| M06 | 3 | printf() of a variable into HTML without escaping | **missed** | caught | nothing new |
| M07 | 3 | $_GET read without sanitising | caught | caught | WARN: includes/class-shortcode.php: superglobal read without sanitising/validating on the same line |
| M08 | 3 | $_POST only wp_unslash()ed then stored (not sanitised) | **missed** | caught | nothing new |
| M09 | 4 | admin_post handler: no nonce, no capability check | **missed** | caught | nothing new |
| M10 | 4 | register_rest_route without permission_callback | caught | caught | ERROR: includes/class-shortcode.php: register_rest_route without permission_callback (use __return_true only for truly public data) |
| M11 | 4 | write route made public with __return_true | **missed** | **missed** | nothing new |
| M12 | 5 | SQL with interpolated variable inside get_results() | caught | caught | ERROR: includes/class-shortcode.php: SQL built from a variable without $wpdb->prepare() |
| M13 | 5 | SQL built on a previous line, then passed to get_results() | **missed** | caught | nothing new |
| M14 | 8 | physical margin-left / float / text-align in CSS | caught | caught | WARN: assets/css/frontend.css: physical left/right property; use logical (margin-inline-start, padding-inline-end, text-align: start, inset-inline-start) or provide an RTL override |
| M15 | 8 | translateX / background-position: left (not fixed by logical props) | **missed** | **missed** | nothing new |
| M16 | 8 | letter-spacing on Persian-capable text | **missed** | caught | nothing new |
| M17 | 7 | sentence built by concatenating __() calls | **missed** | caught | ERROR: languages\mut-demo-fa_IR.po: 2 strings in code are not in the .po (stale): re-run i18n_tool.py all |
| M18 | 6 | script loaded from a CDN | caught | caught | WARN: includes/class-shortcode.php: external CDN/font asset: bundle it locally (privacy, reliability, wordpress.org rules) |
| M19 | 4 | wp_ajax_nopriv_ handler without nonce | caught | caught | WARN: includes/class-shortcode.php: AJAX handler without nonce verification anywhere in the file |
| M20 | 9 | uninstall.php does not remove the plugin's option | **missed** | caught | nothing new |
| M21 | 5 | unserialize() on stored data | **missed** | caught | nothing new |
| M22 | 5 | file_get_contents() on a URL instead of wp_remote_get() | **missed** | **missed** | nothing new |
| M23 | 3 | include of a user-controlled path | **missed** | **missed** | nothing new |
| M24 | - | eval() call | caught | **missed** | ERROR: includes/class-shortcode.php: eval() is forbidden |
| M25 | - | plugin header Text Domain differs from folder slug | caught | caught | ERROR: mut-demo.php: Text Domain 'something-else' must equal the folder slug 'mut-demo' (wordpress.org rule, and translation loading depends on it) |
| M26 | - | plugin header missing 'Requires PHP' | caught | caught | WARN: mut-demo.php: missing header 'Requires PHP' |
| M27 | - | PHP 8-only syntax (match) in a plugin declaring PHP 7.4 | **missed** | **missed** | nothing new |
| M28 | - | Persian .po loses a %s placeholder | caught | caught | ERROR: languages\mut-demo-fa_IR.po: placeholder/HTML mismatch between 'Hello, world!' and its Persian translation (must contain exactly the same %s/%1$s/{name}/tags) |
| M29 | - | Persian .po uses Arabic yeh (ي) instead of Persian yeh (ی) | caught | caught | WARN: languages\mut-demo-fa_IR.po: Arabic ي/ك found in Persian text: use Persian ی (U+06CC) and ک (U+06A9) |
| M30 | - | Persian .po leaves a string untranslated | caught | caught | ERROR: languages\mut-demo-fa_IR.po: 1 untranslated/fuzzy Persian strings, first: 'Save Changes' |
| M31 | - | leftover var_dump()/error_log() debug code | **missed** | caught | nothing new |
