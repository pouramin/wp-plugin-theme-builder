# QA, verification and delivery

## Verification ladder (use as many rungs as the environment allows)

1. **Always**: `python3 scripts/check_project.py <dir>`: headers, text-domain match, ABSPATH guards, escaping/sanitizing heuristics, SQL prepare, REST `permission_callback`, RTL-unsafe CSS, hard-coded template text, translations present and complete, placeholder parity, `php -l` when PHP exists.
2. **Translations**: `python3 scripts/i18n_tool.py status <dir> --lang fa_IR` → nothing untranslated; `.mo` newer than `.po`.
3. **PHPCS** (if Composer is available): `composer global require wp-coding-standards/wpcs phpcompatibility/phpcompatibility-wp dealerdirect/phpcodesniffer-composer-installer` then `phpcs --standard=WordPress,PHPCompatibilityWP --runtime-set testVersion 7.4- <dir>`.
4. **Run it in WordPress**, any one of: WordPress Playground (browser or `npx @wp-playground/cli`), `npx @wordpress/env start` (Docker), a local WP + WP-CLI (`wp plugin activate slug`, `wp theme activate slug`, `wp theme is-block`, `wp eval` smoke calls). Turn on `WP_DEBUG`, `WP_DEBUG_LOG`, `SCRIPT_DEBUG`; the log must stay empty while you click through every screen.
   **No Docker, no PHP, no WP-CLI?** WordPress Playground runs real WordPress from Node alone (`npm i @wp-playground/cli`). Verified recipe (it found a fatal that every static check missed):
   ```bash
   node node_modules/@wp-playground/cli/cli.js run-blueprint --blueprint bp.json --php 7.4 \
        --mount-dir /abs/path/slug /wordpress/wp-content/plugins/slug \
        --mount-dir /abs/path/out  /results          # a folder the PHP probe can write results into
   ```
   `bp.json` = `{ "preferredVersions": {"php":"7.4","wp":"latest"}, "steps": [ defineWpConfigConsts WP_DEBUG/WP_DEBUG_LOG, activatePlugin | activateTheme, runPHP "<?php require '/wordpress/wp-load.php'; ... file_put_contents('/results/x.json', ...);" ] }`. Pin the PHP version in the blueprint (the `--php` flag alone was ignored). In Git Bash set `MSYS_NO_PATHCONV=1` or the `/wordpress/...` mount path is rewritten. To test Persian, force the locale from a mu-plugin (`pre_determine_locale` + `locale` filters returning `fa_IR`); the `WPLANG` option alone is not honoured. In the probe call `do_shortcode()`, REST routes (`rest_do_request`), save handlers with and without nonce / capability, and check `wp-content/debug.log` afterwards. First run downloads WordPress (about a minute).
   **Serving a theme to a browser** (needed for anything that moves): `node node_modules/@wp-playground/cli/cli.js server --blueprint bp.json --php 7.4 --port 9410 --mount-dir /abs/path/slug /wordpress/wp-content/themes/slug` (Git Bash: prefix `MSYS_NO_PATHCONV=1`), then open `http://127.0.0.1:9410/` in a **visible** browser tab (a hidden tab throttles animation frames and gives false results). For the motion module, put `assets/motion/demo.html` in a page and evaluate `benchmarks/motion/browser_checks.js` (23 checks: reveals, text splitting, counters, marquee direction in RTL, fail-safe, reduced motion, no JavaScript).
   Always run the Jalali/date path once on a site whose timezone is the default `+00:00`: `IntlDateFormatter` throws on offset timezones (see the recipe in `i18n-persian-rtl.md`).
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
