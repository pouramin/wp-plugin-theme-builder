#!/usr/bin/env python3
"""
tokens_to_theme_json.py - apply a design-token set to a WordPress block theme's theme.json.

The tokens come from the sibling skill `ui-ux-design-engine` (scripts/generate_tokens.py writes
tokens.flat.json with a "light" and a "dark" theme). This script turns the semantic roles into what a
block theme understands, and refuses to write anything whose text/background pairs fall below WCAG AA:

    tokens.flat.json  ->  theme.json  settings.color.palette        (light roles)
                                      settings.typography.fontSizes (font.size.*)
                                      settings.spacing.spacingSizes (space.*, WordPress slugs 20-80)
                                      styles.color / link / button  (reference the presets)
                      ->  styles/dark.json                          (style variation with the dark palette)

It never touches fontFamilies, layout, templateParts, templates or patterns, and keeps the palette slugs
the scaffold already uses (base, contrast, primary, secondary), so existing templates keep working.
Names and the variation title are plain English: run scripts/i18n_tool.py afterwards and translate them.

Usage:
    python scripts/tokens_to_theme_json.py <tokens.flat.json | tokens-dir> --theme <theme-dir>
           [--no-dark] [--min-contrast 4.5] [--allow-low-contrast] [--adopt-line-height] [--dry-run]

Exit codes: 0 written (or dry run), 1 contrast below threshold (nothing written), 2 bad input.
Standard library only.
"""
import argparse
import json
import os
import re
import sys

SCHEMA = "https://schemas.wp.org/trunk/theme.json"

# (slug, English name, token). Slugs base/contrast/primary/secondary match the scaffold.
PALETTE = [
    ("base", "Base", "color.bg.canvas"),
    ("surface", "Surface", "color.bg.surface"),
    ("secondary", "Secondary", "color.bg.subtle"),
    ("contrast", "Contrast", "color.text.primary"),
    ("contrast-muted", "Muted text", "color.text.secondary"),
    ("border", "Border", "color.border.default"),
    ("primary", "Primary", "color.accent.default"),
    ("primary-hover", "Primary hover", "color.accent.hover"),
    ("on-primary", "On primary", "color.text.on-accent"),
    ("link", "Link", "color.accent.text"),
]
STATUS = [("success", "Success"), ("warning", "Warning"), ("danger", "Danger"), ("info", "Info")]
REQUIRED = [t for _s, _n, t in PALETTE]

# font.size.<key> -> (slug, English name)
FONT_SIZES = [
    ("xs", "x-small", "Extra small"), ("sm", "small", "Small"), ("base", "medium", "Medium"),
    ("lg", "large", "Large"), ("xl", "x-large", "Extra large"), ("2xl", "xx-large", "Huge"),
    ("3xl", "display", "Display"), ("4xl", "display-l", "Display large"), ("5xl", "display-xl", "Display extra large"),
]
# WordPress spacing slugs 20-80 -> space.* token. 30/40/50/60 equal the scaffold's values exactly.
SPACING = [
    ("20", "X-small", "space.2"), ("30", "Small", "space.3"), ("40", "Medium", "space.6"),
    ("50", "Large", "space.12"), ("60", "Extra large", "space.20"), ("70", "2X large", "space.24"),
    ("80", "3X large", "space.32"),
]

# (foreground slug, background slug) pairs that must reach the contrast threshold in BOTH themes.
PAIRS = [
    ("contrast", "base"), ("contrast", "surface"), ("contrast", "secondary"), ("contrast-muted", "base"),
    ("link", "base"), ("on-primary", "primary"),
] + [(s, "base") for s, _n in STATUS]


class InputError(Exception):
    pass


# ----------------------------------------------------------------------------- colour maths
def _hex_to_rgb(value):
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", value.strip())
    if not m:
        raise InputError(f"colour {value!r} is not a #rgb / #rrggbb hex value")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(value):
    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in _hex_to_rgb(value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# ----------------------------------------------------------------------------- input
def load_tokens(path):
    p = os.path.join(path, "tokens.flat.json") if os.path.isdir(path) else path
    if not os.path.isfile(p):
        raise InputError(f"{p} not found. Generate it with: python <ui-ux-design-engine>/scripts/generate_tokens.py --brand '#hex' --out <dir>")
    try:
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError as e:
        raise InputError(f"{p} is not valid JSON: {e}")
    if not isinstance(data, dict) or "light" not in data:
        raise InputError(f"{p} has no 'light' theme: expected the tokens.flat.json written by generate_tokens.py")
    return data["light"], data.get("dark")


def need(tokens, key, theme):
    if key not in tokens:
        raise InputError(f"token {key!r} missing from the {theme} theme (is this a tokens.flat.json from generate_tokens.py?)")
    return tokens[key]


def palette_for(tokens, theme):
    out = []
    for slug, name, key in PALETTE:
        out.append({"slug": slug, "name": name, "color": need(tokens, key, theme)})
    for slug, name in STATUS:
        key = f"color.status.{slug}.fg"
        if key in tokens:
            out.append({"slug": slug, "name": name, "color": tokens[key]})
    return out


def check_pairs(palette, theme, threshold):
    by = {e["slug"]: e["color"] for e in palette}
    rows = []
    for fg, bg in PAIRS:
        if fg in by and bg in by:
            rows.append((theme, fg, bg, contrast(by[fg], by[bg])))
    return rows


# ----------------------------------------------------------------------------- build
def build(light, dark, theme_json, adopt_line_height):
    cfg = theme_json if isinstance(theme_json, dict) else {}
    cfg.setdefault("$schema", SCHEMA)
    cfg["version"] = 3
    settings = cfg.setdefault("settings", {})
    settings.setdefault("color", {})["palette"] = palette_for(light, "light")

    sizes = []
    for key, slug, name in FONT_SIZES:
        tk = f"font.size.{key}"
        if tk in light:
            entry = {"slug": slug, "name": name, "size": light[tk]}
            if "clamp(" in light[tk]:
                entry["fluid"] = False  # already fluid: stop WordPress from computing a second clamp()
            sizes.append(entry)
    if sizes:
        settings.setdefault("typography", {})["fontSizes"] = sizes

    spacing = [{"slug": s, "name": n, "size": light[t]} for s, n, t in SPACING if t in light]
    if spacing:
        settings.setdefault("spacing", {})["spacingSizes"] = spacing

    styles = cfg.setdefault("styles", {})
    styles.setdefault("color", {}).update({
        "background": "var(--wp--preset--color--base)",
        "text": "var(--wp--preset--color--contrast)",
    })
    elements = styles.setdefault("elements", {})
    link = elements.setdefault("link", {})
    link.setdefault("color", {})["text"] = "var(--wp--preset--color--link)"
    link[":hover"] = {"color": {"text": "var(--wp--preset--color--primary-hover)"}}
    button = elements.setdefault("button", {})
    button["color"] = {"background": "var(--wp--preset--color--primary)", "text": "var(--wp--preset--color--on-primary)"}
    button[":hover"] = {"color": {"background": "var(--wp--preset--color--primary-hover)"}}
    if "radius.md" in light:
        button.setdefault("border", {})["radius"] = light["radius.md"]
    if adopt_line_height:
        body = light.get("typography.body")
        if isinstance(body, dict) and "lineHeight" in body:
            styles.setdefault("typography", {})["lineHeight"] = str(body["lineHeight"])

    variation = None
    if dark:
        variation = {"$schema": SCHEMA, "version": 3, "title": "Dark",
                     "settings": {"color": {"palette": palette_for(dark, "dark")}}}
    return cfg, variation


def dump(obj):
    return json.dumps(obj, indent="\t", ensure_ascii=False) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tokens", help="tokens.flat.json, or the folder generate_tokens.py wrote")
    ap.add_argument("--theme", required=True, help="block theme folder (contains theme.json or will)")
    ap.add_argument("--no-dark", action="store_true", help="do not write styles/dark.json")
    ap.add_argument("--min-contrast", type=float, default=4.5, help="WCAG ratio every text pair must reach (default 4.5)")
    ap.add_argument("--allow-low-contrast", action="store_true", help="write the files even when a pair is below the threshold")
    ap.add_argument("--adopt-line-height", action="store_true",
                    help="also copy typography.body.lineHeight (default keeps yours: Persian wants 1.7+)")
    ap.add_argument("--dry-run", action="store_true", help="print the result, write nothing")
    a = ap.parse_args(argv)

    try:
        light, dark = load_tokens(a.tokens)
        theme_dir = os.path.abspath(a.theme)
        tj_path = os.path.join(theme_dir, "theme.json")
        existing = {}
        if os.path.isfile(tj_path):
            with open(tj_path, encoding="utf-8") as fh:
                existing = json.load(fh)
        elif not os.path.isdir(theme_dir):
            raise InputError(f"{theme_dir} is not a folder")
        cfg, variation = build(light, None if a.no_dark else dark, existing, a.adopt_line_height)
        if not a.no_dark and dark is None:
            print("note: tokens have no 'dark' theme; styles/dark.json not written")
    except (InputError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    rows = check_pairs(cfg["settings"]["color"]["palette"], "light", a.min_contrast)
    if variation:
        rows += check_pairs(variation["settings"]["color"]["palette"], "dark", a.min_contrast)
    bad = [r for r in rows if r[3] < a.min_contrast]
    print(f"contrast (need {a.min_contrast}:1): {len(rows) - len(bad)}/{len(rows)} pairs pass")
    for theme, fg, bg, ratio in bad:
        print(f"  FAIL {theme}: {fg} on {bg} = {ratio:.2f}:1")
    if bad and not a.allow_low_contrast:
        print("nothing written. Regenerate the tokens (generate_tokens.py picks compliant steps) or pass --allow-low-contrast.", file=sys.stderr)
        return 1

    if a.dry_run:
        print(dump(cfg))
        if variation:
            print(dump(variation))
        return 0

    with open(tj_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(dump(cfg))
    print(f"wrote {tj_path}: {len(cfg['settings']['color']['palette'])} colours, "
          f"{len(cfg['settings'].get('typography', {}).get('fontSizes', []))} font sizes, "
          f"{len(cfg['settings'].get('spacing', {}).get('spacingSizes', []))} spacing sizes")
    if variation:
        vdir = os.path.join(theme_dir, "styles")
        os.makedirs(vdir, exist_ok=True)
        with open(os.path.join(vdir, "dark.json"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(dump(variation))
        print(f"wrote {os.path.join(vdir, 'dark.json')} (style variation \"Dark\")")
    print("next: python scripts/i18n_tool.py all <theme> --lang fa_IR   (new colour / size names need Persian), then check_project.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
