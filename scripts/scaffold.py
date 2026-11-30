#!/usr/bin/env python3
"""
scaffold.py - create a WordPress plugin, Elementor addon, block theme, classic theme or child theme
skeleton that is already translation-ready (English source + Persian fa_IR) and RTL-safe.

Usage:
    python3 scaffold.py <type> --name "My Plugin" [--slug my-plugin] [--out DIR]
                        [--author NAME] [--description TEXT] [--uri URL]
                        [--prefix my_plugin] [--no-i18n] [--no-font]
                        [--digits fa] [--fd-weights 400,500,700] [--parent parent-slug] [--motion]

    type: plugin | elementor-addon | block-theme | classic-theme | child-theme

    block-theme    Site Editor theme: theme.json, templates, patterns (no page builder needed).
    classic-theme  PHP-template theme that works with Elementor (Theme Builder header/footer locations when
                   Elementor Pro is active, plain fallbacks otherwise) and with no builder at all.
    child-theme    Child of an existing theme: needs --parent <parent-folder-slug>.

    --digits fa    Themes only. Also bundle the official Vazirmatn "Farsi-Digits" build (Latin 0-9 are drawn as
                   Persian digits) and use it only on Persian pages (html:lang(fa)); English pages keep Latin digits.
                   --fd-weights chooses the static weights to bundle (default 400,500,700; about 48 KB each).

The template files live in ../assets/templates/<type>/ and use these tokens:
    __SLUG__ (kebab-case = folder = text domain)   __NAME__ (display name)
    __PREFIX__ (snake_case, functions/options)      __CONST__ (UPPER_SNAKE constants)
    __NS__ (PHP namespace)  __DESC__  __AUTHOR__  __URI__  __YEAR__  __PARENT__ (child themes)
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, "..", "assets", "templates")
TEXT_EXT = {".php", ".css", ".json", ".html", ".txt", ".md", ".js", ".po", ".pot"}
TYPES = ("plugin", "elementor-addon", "block-theme", "classic-theme", "child-theme")
FONT_TYPES = ("block-theme", "classic-theme")

# Vazirmatn "Farsi-Digits" static weights shipped in the npm package (SIL OFL), weight -> file name part.
FD_NAMES = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium",
            600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
FD_FAMILY = "Vazirmatn FD"


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s


def clean_text(s):
    """Header/PHP-safe text: no quotes, backslashes or comment terminators."""
    s = s.replace("'", "’").replace('"', "”").replace("\\", "/").replace("*/", "* /")
    return " ".join(s.split())


def parse_weights(text):
    try:
        ws = sorted({int(x) for x in text.split(",") if x.strip()})
    except ValueError:
        raise SystemExit("error: --fd-weights must be a comma list such as 400,500,700")
    bad = [w for w in ws if w not in FD_NAMES]
    if bad or not ws:
        raise SystemExit(f"error: --fd-weights values must be among {sorted(FD_NAMES)}")
    return ws


def fetch_vazirmatn(dest_dir, fd_weights=()):
    """Best-effort: download Vazirmatn (SIL OFL) through npm: the variable font, OFL.txt and,
    when fd_weights is given, the static Farsi-Digits weights."""
    # Use the resolved path: on Windows `npm` is `npm.cmd`, which subprocess cannot start by bare name.
    npm = shutil.which("npm")
    if not npm:
        return False, "npm not found"
    with tempfile.TemporaryDirectory() as tmp:
        try:
            subprocess.run([npm, "pack", "vazirmatn", "--silent"], cwd=tmp, check=True,
                           capture_output=True, timeout=120)
            tgz = next(f for f in os.listdir(tmp) if f.endswith(".tgz"))
            # tarfile instead of the `tar` binary: bsdtar/GNU tar treat "[wght]" in the member name as a glob.
            os.makedirs(dest_dir, exist_ok=True)
            wanted = {"package/fonts/webfonts/Vazirmatn[wght].woff2": "Vazirmatn-VF.woff2",
                      "package/OFL.txt": "OFL.txt"}
            for w in fd_weights:
                part = FD_NAMES[w]
                wanted[f"package/misc/Farsi-Digits/fonts/webfonts/Vazirmatn-FD-{part}.woff2"] = f"Vazirmatn-FD-{part}.woff2"
            with tarfile.open(os.path.join(tmp, tgz), "r:gz") as tf:
                for member, out_name in wanted.items():
                    src = tf.extractfile(member)
                    if src is None:
                        raise FileNotFoundError(member)
                    with open(os.path.join(dest_dir, out_name), "wb") as fh:
                        shutil.copyfileobj(src, fh)
            return True, "ok"
        except Exception as exc:  # network blocked, npm missing registry, etc.
            return False, str(exc)


def apply_digits_fa(dst, kind, weights):
    """Wire the Farsi-Digits weights in, scoped to Persian pages (html:lang(fa)) so English keeps Latin digits."""
    style = os.path.join(dst, "style.css")
    note = ("\n/*\n * Persian digits. Vazirmatn FD draws Latin 0-9 as Persian digits in ALL text it styles, including a\n"
            " * phone number or order code inside an English sentence, so it is scoped to Persian pages. English pages\n"
            " * keep Latin digits. Wrap anything that must stay Latin in <span class=\"digits-latin\">.\n"
            " * The text itself stays Latin digits (copy, search and screen readers are unaffected).\n */\n")
    if kind == "block-theme":
        tj_path = os.path.join(dst, "theme.json")
        with open(tj_path, encoding="utf-8") as fh:
            tj = json.load(fh)
        fam = {
            "name": FD_FAMILY, "slug": "vazirmatn-fd",
            "fontFamily": f'"{FD_FAMILY}", Vazirmatn, Tahoma, system-ui, sans-serif',
            "fontFace": [{"fontFamily": FD_FAMILY, "fontWeight": str(w), "fontStyle": "normal", "fontDisplay": "swap",
                          "src": [f"file:./assets/fonts/Vazirmatn-FD-{FD_NAMES[w]}.woff2"]} for w in weights],
        }
        tj["settings"]["typography"]["fontFamilies"].insert(1, fam)
        with open(tj_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(tj, indent="\t", ensure_ascii=False) + "\n")
        css = (note + "html:lang(fa) body {\n\tfont-family: var(--wp--preset--font-family--vazirmatn-fd);\n}\n\n"
               ".digits-latin {\n\tfont-family: var(--wp--preset--font-family--vazirmatn);\n}\n")
    else:  # classic-theme: the template's style.css has a marker block and a --font-body variable
        faces = "".join(
            f"@font-face {{\n\tfont-family: \"{FD_FAMILY}\";\n\tsrc: url(\"assets/fonts/Vazirmatn-FD-{FD_NAMES[w]}.woff2\") format(\"woff2\");\n"
            f"\tfont-weight: {w};\n\tfont-style: normal;\n\tfont-display: swap;\n}}\n" for w in weights)
        css = (note + faces + f"\nhtml:lang(fa) {{\n\t--font-body: \"{FD_FAMILY}\", Vazirmatn, Tahoma, system-ui, sans-serif;\n}}\n\n"
               ".digits-latin {\n\tfont-family: Vazirmatn, Tahoma, system-ui, sans-serif;\n}\n")
    with open(style, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(css)


MOTION_FILES = (("motion.css", os.path.join("assets", "motion", "motion.css")),
                ("motion.js", os.path.join("assets", "motion", "motion.js")),
                ("motion.php", os.path.join("inc", "motion.php")))


def apply_motion(dst, tokens):
    """Copy the motion module (assets/motion/) into a theme and load it from functions.php."""
    src_dir = os.path.abspath(os.path.join(HERE, "..", "assets", "motion"))
    for src_name, rel in MOTION_FILES:
        target = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(os.path.join(src_dir, src_name), encoding="utf-8") as fh:
            body = fh.read()
        for k, v in tokens.items():
            body = body.replace(k, v)
        with open(target, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
    fn = os.path.join(dst, "functions.php")
    with open(fn, encoding="utf-8") as fh:
        php = fh.read()
    line = "require_once get_template_directory() . '/inc/motion.php';\n"
    marker = "defined( 'ABSPATH' ) || exit;\n"
    if line not in php and marker in php:
        php = php.replace(marker, marker + "\n" + line, 1)
        with open(fn, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(php)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("type", choices=TYPES)
    ap.add_argument("--name", required=True, help="Human-readable name (any language)")
    ap.add_argument("--slug", help="kebab-case folder/text-domain; required if --name is not ASCII")
    ap.add_argument("--prefix", help="snake_case prefix for functions/options (default: slug with underscores)")
    ap.add_argument("--author", default="Your Name")
    ap.add_argument("--description", default="A WordPress project generated with wp-plugin-theme-builder.")
    ap.add_argument("--uri", default="https://example.com/")
    ap.add_argument("--name-fa", help="Persian display name (seeds the fa_IR translation)")
    ap.add_argument("--description-fa", help="Persian description (seeds the fa_IR translation)")
    ap.add_argument("--out", default=".", help="parent directory for the new folder")
    ap.add_argument("--no-i18n", action="store_true", help="skip .pot/.po/.mo generation")
    ap.add_argument("--no-font", action="store_true", help="block-theme / classic-theme: do not fetch the Vazirmatn font")
    ap.add_argument("--digits", choices=("latin", "fa"), default="latin",
                    help="themes: 'fa' also bundles Vazirmatn Farsi-Digits, used only on Persian pages")
    ap.add_argument("--fd-weights", default="400,500,700", help="Farsi-Digits weights to bundle with --digits fa")
    ap.add_argument("--parent", help="child-theme: folder slug of the parent theme (its Template: value)")
    ap.add_argument("--motion", action="store_true",
                    help="themes: add the motion module (scroll reveal, image wipe, text reveal, counters, marquee, parallax, "
                         "magnetic/cursor, typed text, optional preloader); effects switch on by CSS class")
    a = ap.parse_args()

    slug = a.slug or slugify(a.name)
    if not re.fullmatch(r"[a-z][a-z0-9-]*[a-z0-9]", slug or ""):
        sys.exit("error: need --slug in lowercase letters/digits/hyphens (e.g. my-plugin)")
    prefix = a.prefix or slug.replace("-", "_")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", prefix):
        sys.exit("error: --prefix must be snake_case")
    if len(prefix) < 4:
        print(f"warn: prefix '{prefix}' is short; 4+ characters avoid collisions with other plugins")
    if a.type == "child-theme":
        if not a.parent or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", a.parent):
            sys.exit("error: child-theme needs --parent <parent theme folder slug>, e.g. --parent twentytwentyfive")
        if a.parent == slug:
            sys.exit("error: the child theme's slug must differ from its parent's")
    weights = parse_weights(a.fd_weights)
    if a.digits == "fa" and a.type not in FONT_TYPES:
        print(f"warn: --digits fa applies to block-theme and classic-theme; ignored for {a.type}")

    ns = "".join(p.capitalize() for p in prefix.split("_") if p)
    tokens = {
        "__SLUG__": slug, "__NAME__": clean_text(a.name), "__PREFIX__": prefix,
        "__CONST__": prefix.upper(), "__NS__": ns, "__DESC__": clean_text(a.description),
        "__AUTHOR__": clean_text(a.author), "__URI__": a.uri.strip(), "__YEAR__": "2026",
        "__PARENT__": a.parent or "",
    }

    src = os.path.abspath(os.path.join(TEMPLATES, a.type))
    dst = os.path.abspath(os.path.join(a.out, slug))
    if os.path.exists(dst):
        sys.exit(f"error: {dst} already exists")

    def sub(text):
        for k, v in tokens.items():
            text = text.replace(k, v)
        return text

    for dirpath, _dirs, files in os.walk(src):
        rel_dir = os.path.relpath(dirpath, src)
        target_dir = os.path.join(dst, "" if rel_dir == "." else sub(rel_dir))
        os.makedirs(target_dir, exist_ok=True)
        for fn in files:
            s, d = os.path.join(dirpath, fn), os.path.join(target_dir, sub(fn))
            if os.path.splitext(fn)[1] in TEXT_EXT:
                with open(s, encoding="utf-8") as fh:
                    body = fh.read()
                with open(d, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(sub(body))
            else:
                shutil.copy(s, d)
    os.makedirs(os.path.join(dst, "languages"), exist_ok=True)

    print(f"created {a.type}: {dst}")
    if a.motion:
        if a.type in FONT_TYPES:
            apply_motion(dst, tokens)
            print("motion: assets/motion/{motion.css,motion.js} + inc/motion.php (classes .mo-*; references/motion-effects.md)")
        else:
            print(f"warn: --motion applies to block-theme and classic-theme; ignored for {a.type} "
                  "(a child theme inherits the parent's motion module)")
    if a.type in FONT_TYPES:
        use_fd = a.digits == "fa"
        if use_fd:
            apply_digits_fa(dst, a.type, weights)
        if not a.no_font:
            ok, msg = fetch_vazirmatn(os.path.join(dst, "assets", "fonts"), weights if use_fd else ())
            what = "Vazirmatn variable + Farsi-Digits weights " + ",".join(map(str, weights)) if use_fd else "Vazirmatn variable woff2"
            print(f"font: {what} + OFL.txt bundled" if ok else
                  f"font: not fetched ({msg}). Put the woff2 files in assets/fonts/ (see references/i18n-persian-rtl.md); the theme falls back to Tahoma/system fonts meanwhile.")

    if not a.no_i18n:
        tool = os.path.join(HERE, "i18n_tool.py")
        gloss_path = os.path.join(HERE, "..", "assets", "fa-glossary.json")
        gloss = json.load(open(gloss_path, encoding="utf-8"))
        if a.name_fa:
            gloss[tokens["__NAME__"]] = a.name_fa
        if a.description_fa:
            gloss[tokens["__DESC__"]] = a.description_fa
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmpf:
            json.dump(gloss, tmpf, ensure_ascii=False)
        subprocess.run([sys.executable, tool, "all", dst, "--lang", "fa_IR", "--glossary", tmpf.name], check=False)
        os.unlink(tmpf.name)

    print("\nnext: implement the user's features, then run")
    print(f"  python3 {os.path.join(HERE, 'check_project.py')} {dst}")


if __name__ == "__main__":
    main()
