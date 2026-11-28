# QA, verification and delivery

## Verification ladder (use as many rungs as the environment allows)

1. **Always**: `python3 scripts/check_project.py <dir>`: headers, text-domain match, ABSPATH guards, escaping/sanitizing heuristics, SQL prepare, REST `permission_callback`, RTL-unsafe CSS, hard-coded template text, translations present and complete, placeholder parity, `php -l` when PHP exists.
2. **Translations**: `python3 scripts/i18n_tool.py status <dir> --lang fa_IR` → nothing untranslated; `.mo` newer than `.po`.
3. **PHPCS** (if Composer is available): `composer global require wp-coding-standards/wpcs phpcompatibility/phpcompatibility-wp dealerdirect/phpcodesniffer-composer-installer` then `phpcs --standard=WordPress,PHPCompatibilityWP --runtime-set testVersion 7.4- <dir>`.
4. **Run it in WordPress**, any one of: WordPress Playground (browser or `npx @wp-playground/cli`), `npx @wordpress/env start` (Docker), a local WP + WP-CLI (`wp plugin activate slug`, `wp theme activate slug`, `wp theme is-block`, `wp eval` smoke calls). Turn on `WP_DEBUG`, `WP_DEBUG_LOG`, `SCRIPT_DEBUG`; the log must stay empty while you click through every screen.
5. **Plugin Check** (official wordpress.org plugin) for plugins; **Theme Check** / Theme Unit Test data for themes.
6. **Persian/RTL visual pass** in the actual locale (see `i18n-persian-rtl.md` §8), plus English LTR.
7. **Accessibility** quick pass: keyboard-only, contrast, labels; axe DevTools or Lighthouse if a browser is available.

If rungs 4-7 were not possible, say exactly that in the report: "statically checked and linted; not run inside WordPress". Never write "tested" for something that was only read.

## Pre-delivery checklist

- [ ] Headers complete (name, description, version, requires WP/PHP, license, text domain = slug, domain path); version equal in header, `readme.txt` stable tag, and constant.
- [ ] `readme.txt` (plugins) accurate: description, installation, FAQ, changelog; theme `readme.txt` credits fonts/images and licenses.
- [ ] Every user-visible string translatable; `languages/` has `.pot`, `fa_IR` `.po`, `.mo`; zero untranslated.
- [ ] No physical left/right CSS (or RTL overrides shipped); Persian font bundled with `OFL.txt`.
- [ ] No external CDN/font/script, no tracking, no remote code, no debug code (`var_dump`, `error_log` left in, `console.log`).
- [ ] Capability + nonce on every state-changing action; REST `permission_callback` everywhere.
- [ ] Uninstall removes its data; deactivation unschedules cron.
- [ ] Nothing in `build/` or `node_modules/` that should not ship; dev files excluded (`package_zip.py` does this).
- [ ] Screenshot (1200×900 theme, 772×250 plugin banner optional) if distributing publicly.

## Packaging

`python3 scripts/package_zip.py <dir> --out ./dist` → `slug-version.zip` with `slug/` at the zip root (required by WordPress's installer). It refuses to package when the checker reports errors. For Gutenberg blocks include the compiled `build/` directory, exclude `src/` only if not required (keep `src/` for open-source transparency when the plugin is GPL).

## Handover message

Deliverables (zip + source folder) → what it does → install/activate steps → settings location → verification status (what was and was not run) → assumptions → what the user must provide (keys, license choices, branding). Offer one next step (for example, adding the bilingual-content integration, or more patterns).

## Iterating on an existing project

When the user supplies an existing plugin/theme: read headers and structure first, keep their prefix/text domain/coding style, add features without reformatting unrelated files, run `i18n_tool.py all` after string changes (it keeps existing translations), run `check_project.py` before and after to show the delta, bump version and changelog.
