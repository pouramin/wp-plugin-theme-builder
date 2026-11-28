#!/usr/bin/env python3
"""
scaffold.py - create a WordPress plugin, Elementor addon or block theme skeleton that is
already translation-ready (English source + Persian fa_IR) and RTL-safe.

Usage:
    python3 scaffold.py <type> --name "My Plugin" [--slug my-plugin] [--out DIR]
                        [--author NAME] [--description TEXT] [--uri URL]
                        [--prefix my_plugin] [--no-i18n] [--no-font]

    type: plugin | elementor-addon | block-theme

The template files live in ../assets/templates/<type>/ and use these tokens:
    __SLUG__ (kebab-case = folder = text domain)   __NAME__ (display name)
    __PREFIX__ (snake_case, functions/options)      __CONST__ (UPPER_SNAKE constants)
    __NS__ (PHP namespace)  __DESC__  __AUTHOR__  __URI__  __YEAR__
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
TYPES = ("plugin", "elementor-addon", "block-theme")


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s


def clean_text(s):
    """Header/PHP-safe text: no quotes, backslashes or comment terminators."""
    s = s.replace("'", "’").replace('"', "”").replace("\\", "/").replace("*/", "* /")
    return " ".join(s.split())


def fetch_vazirmatn(dest_dir):
    """Best-effort: download the Vazirmatn variable font (SIL OFL) through npm."""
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
    ap.add_argument("--no-font", action="store_true", help="block-theme: do not fetch the Vazirmatn font")
    a = ap.parse_args()

    slug = a.slug or slugify(a.name)
    if not re.fullmatch(r"[a-z][a-z0-9-]*[a-z0-9]", slug or ""):
        sys.exit("error: need --slug in lowercase letters/digits/hyphens (e.g. my-plugin)")
    prefix = a.prefix or slug.replace("-", "_")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", prefix):
        sys.exit("error: --prefix must be snake_case")
    if len(prefix) < 4:
        print(f"warn: prefix '{prefix}' is short; 4+ characters avoid collisions with other plugins")

    ns = "".join(p.capitalize() for p in prefix.split("_") if p)
    tokens = {
        "__SLUG__": slug, "__NAME__": clean_text(a.name), "__PREFIX__": prefix,
        "__CONST__": prefix.upper(), "__NS__": ns, "__DESC__": clean_text(a.description),
        "__AUTHOR__": clean_text(a.author), "__URI__": a.uri.strip(), "__YEAR__": "2026",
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
    if a.type == "block-theme" and not a.no_font:
        ok, msg = fetch_vazirmatn(os.path.join(dst, "assets", "fonts"))
        print("font: Vazirmatn variable woff2 + OFL.txt bundled" if ok else
              f"font: not fetched ({msg}). Put Vazirmatn-VF.woff2 in assets/fonts/ (see references/i18n-persian-rtl.md); the theme falls back to Tahoma/system fonts meanwhile.")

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
