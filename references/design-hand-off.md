# Design hand-off to `ui-ux-design-engine` (optional companion skill)

Contents: 1 When · 2 Is it installed · 3 Who decides what · 4 The flow · 5 What the bridge maps · 6 Rules that still apply · 7 Not verified

This skill builds correct, translated, installable WordPress code. The companion skill
[`ui-ux-design-engine`](https://github.com/pouramin/ui-ux-design-engine) (MIT) decides what the interface should
*look like* and measures it: art direction, a contrast-checked token set, responsive / accessibility / RTL checks.
Use it when look and feel is part of the job. It is never required; everything else here works without it.

## 1. When to hand off

| Hand off | Do not |
|---|---|
| New block theme, a pattern set, a landing / shop / blog design | A plugin whose UI is core's settings screens |
| "Redesign", "make it look professional", a brand colour or style direction | One-line CSS fix, a new shortcode, a REST endpoint |
| Accessibility or phone-layout complaints about a theme | Translation-only work |
| Styling an Elementor widget or addon's front end | Anything the user said to keep as is |

## 2. Is it installed?

Look for a skill named `ui-ux-design-engine`.

* **Claude Code / claude.ai:** it appears in the skill list; invoke it with the Skill tool by that name.
* **Codex and others:** open `<skills-folder>/ui-ux-design-engine/SKILL.md` and follow it.
* **Not installed:** say so once in one sentence, give the install link, and continue with this skill's own
  defaults (the scaffold's palette, `block-theme-development.md`). Do not stall, and do not paraphrase the
  other skill from memory.

Its rendered tools need Node 18+, Playwright and a Chromium. Its Python tools (tokens, contrast, audit) need only
Python 3.9. If no browser is available it has a "Lite" tier that works without one; let it choose the tier and
repeat which tier was used in your report.

## 3. Who decides what

| Question | Owner |
|---|---|
| Product fit, art direction, palette, type scale, spacing, component look, states | `ui-ux-design-engine` |
| Which files exist, `theme.json` structure, patterns vs templates, PHP, security | this skill |
| Every visible string translatable, `.pot/.po/.mo`, Persian wording, packaging | this skill |
| Persian font, digits, ZWNJ, logical CSS | both agree (`i18n-persian-rtl.md` here, `references/persian-rtl.md` there). If they differ, keep this skill's file rules (bundled Vazirmatn, no CDN) and the other skill's measured results |
| "Is it done?" for the visual side | `ui-ux-design-engine` (its tier and checks), then `check_project.py` here for the WordPress side |

## 4. The flow (block theme)

1. **Brief.** Product, audience, languages, brand colour if any. Let the design skill choose the direction and tier.
2. **Generate tokens** (Python only, no network):
   ```bash
   python <ui-ux-design-engine>/scripts/generate_tokens.py --brand "#9a3412" --preset scandinavian \
          --script arabic --out ./design-tokens
   ```
   `--script arabic` sets Persian-friendly line heights. The generator picks colour steps by measurement, light and dark.
3. **Scaffold** the theme as usual (`scaffold.py block-theme ...`).
4. **Apply the tokens** with the bridge:
   ```bash
   python $SKILL/scripts/tokens_to_theme_json.py ./design-tokens --theme ./build/my-theme
   ```
   It rewrites the palette, font sizes and spacing in `theme.json`, points link and button styles at the presets,
   writes `styles/dark.json`, and **writes nothing if any text pair is under 4.5:1** (`--min-contrast`,
   `--allow-low-contrast`). `--dry-run` shows the result first.
5. **Build the patterns and templates** from the design skill's direction, using the new presets
   (`var(--wp--preset--color--primary)`, `has-link-color`, ...). All visible text still goes into PHP patterns.
6. **Localise:** `i18n_tool.py all <theme> --lang fa_IR`. The glossary already holds Persian for the names the bridge
   creates; translate anything new you add. (They have not been reviewed by a native speaker.)
7. **Verify:** `check_project.py`, then the design skill's own checks at the tier it picked. Run the theme in real
   WordPress if you can (`qa-and-delivery.md`).

## 5. What the bridge maps

| Token | theme.json |
|---|---|
| `color.bg.canvas / surface / subtle` | palette `base` / `surface` / `secondary` |
| `color.text.primary / secondary / on-accent` | `contrast` / `contrast-muted` / `on-primary` |
| `color.accent.default / hover / text` | `primary` / `primary-hover` / `link` |
| `color.border.default`, `color.status.*.fg` | `border`, `success` `warning` `danger` `info` |
| `font.size.*` | `fontSizes` (already-fluid sizes get `"fluid": false`) |
| `space.2 3 6 12 20 24 32` | `spacingSizes` 20 30 40 50 60 70 80 (30-60 equal the scaffold's values) |
| `radius.md` | button `border.radius` |
| the dark theme's colour roles | `styles/dark.json`, title "Dark" |

**Not mapped** (do these by hand if wanted): font families (tokens carry Latin families; Persian keeps the bundled
Vazirmatn), `lineHeight` (opt in with `--adopt-line-height`), letter-spacing (never on Persian), shadows,
motion, z-index, breakpoints, Elementor global colours.

## 6. Rules that still apply

* Raw text in the design skill's HTML templates must become `esc_html__()` strings in patterns; templates stay structural.
* Do not copy font links from tokens or templates. Bundle woff2 locally (`i18n-persian-rtl.md` section 5).
* Dark is a style *variation* the user picks in the Site Editor; do not add a JavaScript theme switcher.
* Never claim WCAG compliance from the contrast gate or from axe: contrast is one measured part of it.

## 7. Not verified

The bridge and the resulting theme were run in real WordPress (see `examples/theme-persian-cafe/after-design-engine`).
Running the design skill's *rendered* checks against a WordPress-served page was **not** tried; do not promise it.
