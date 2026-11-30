#!/usr/bin/env python3
"""
check_project.py - fast static QA for a WordPress plugin / theme / Elementor addon.

It is NOT a replacement for PHPCS + WordPress Coding Standards, Plugin Check or manual
review, but it needs nothing installed (php -l is used when available) and catches the
mistakes agents make most: wrong text domain, missing ABSPATH guard, unescaped output,
unsanitised input, physical left/right CSS that breaks RTL, missing Persian translation.

Usage:  python3 check_project.py <project_dir> [--strict]
Exit code 1 when errors exist (or warnings with --strict).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

SKIP_DIRS = {"node_modules", "vendor", ".git", "build", "dist", "tests"}
I18N_FUNCS = {
    "__": 1, "_e": 1, "esc_html__": 1, "esc_attr__": 1, "esc_html_e": 1, "esc_attr_e": 1,
    "_x": 2, "_ex": 2, "esc_html_x": 2, "esc_attr_x": 2, "_n": 3, "_nx": 4,
}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i18n_tool as t  # noqa: E402  (reuse the argument parser)

findings = []


def add(level, path, line, msg):
    findings.append((level, path, line, msg))


def read(p):
    return open(p, encoding="utf-8", errors="replace").read()


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            yield p, os.path.relpath(p, root).replace(os.sep, "/")


def header(text, field):
    m = re.search(r"^[ \t/*#@]*" + re.escape(field) + r":[ \t]*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def check_headers(root, kind, slug):
    if kind == "plugin":
        main = next((f for f in os.listdir(root) if f.endswith(".php") and "Plugin Name:" in read(os.path.join(root, f))[:8192]), None)
        text, path = read(os.path.join(root, main))[:8192], main
        need = ["Plugin Name", "Description", "Version", "Requires at least", "Requires PHP", "License", "Text Domain", "Domain Path"]
    else:
        path, text = "style.css", read(os.path.join(root, "style.css"))[:8192]
        need = ["Theme Name", "Description", "Version", "Requires at least", "Requires PHP", "License", "Text Domain"]
    for f in need:
        if not header(text, f):
            add("warn", path, 0, f"missing header '{f}'")
    domain = header(text, "Text Domain")
    if domain and domain != slug:
        add("error", path, 0, f"Text Domain '{domain}' must equal the folder slug '{slug}' (wordpress.org rule, and translation loading depends on it)")
    if kind == "plugin" and "Requires Plugins" not in text:
        uses = re.search(r"\\Elementor\\|elementor/|WooCommerce|woocommerce_|ACF|acf_", "".join(read(p) for p, r in walk(root) if r.endswith(".php")))
        if uses:
            add("info", path, 0, "code references another plugin; if it is hosted on wordpress.org add a 'Requires Plugins:' header (WP 6.5+) AND keep a runtime guard")
    return domain


def check_php(root, rel, p, domain, kind):
    src = read(p)
    lines = src.split("\n")
    is_main = kind == "plugin" and os.path.dirname(rel) == "" and "Plugin Name:" in src[:8192]
    is_template_html = rel.endswith(".html")

    if rel.endswith(".php") and not rel.endswith("uninstall.php") and not is_template_html:
        has_decl = re.search(r"^\s*(?:final\s+|abstract\s+)?(?:class|function|trait|interface)\s", src, re.M) or "add_action" in src or "add_filter" in src or "register_" in src
        if has_decl and not re.search(r"defined\(\s*['\"]ABSPATH['\"]\s*\)|ABSPATH", src):
            add("error", rel, 1, "no `defined( 'ABSPATH' ) || exit;` guard: file can be executed directly")
    if rel.endswith("uninstall.php") and "WP_UNINSTALL_PLUGIN" not in src:
        add("error", rel, 1, "uninstall.php must check WP_UNINSTALL_PLUGIN")

    for m in re.finditer(r"\b(eval|create_function|assert)\s*\(", src):
        add("error", rel, src.count("\n", 0, m.start()) + 1, f"{m.group(1)}() is forbidden")
    for m in re.finditer(r"\b(base64_decode|extract|shell_exec|passthru|system|proc_open|popen)\s*\(", src):
        add("warn", rel, src.count("\n", 0, m.start()) + 1, f"{m.group(1)}() is a review flag (obfuscation/security); justify or remove")

    for i, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith(("//", "*", "/*", "#")):
            continue
        # echo of a variable without an escaping function on the line
        if re.search(r"\becho\s+\$", s) and not re.search(r"esc_|wp_kses|absint|intval|\(int\)|number_format|wp_json_encode|selected\(|checked\(|disabled\(", s):
            add("warn", rel, i, "echo of a variable without late escaping (esc_html/esc_attr/esc_url/wp_kses_post)")
        if re.search(r"<\?=\s*\$", s) and not re.search(r"esc_|wp_kses|absint", s):
            add("warn", rel, i, "short-echo of a variable without escaping")
        if re.search(r"\$_(GET|POST|REQUEST|COOKIE|SERVER|FILES)\b", s) and not re.search(r"sanitize_|absint|intval|\(int\)|wp_verify_nonce|isset\(|empty\(|wp_unslash|esc_|filter_var|check_ajax_referer|check_admin_referer|\)\s*\?\s*|in_array", s):
            add("warn", rel, i, "superglobal read without sanitising/validating on the same line")
        if re.search(r"\$wpdb->(query|get_results|get_row|get_var|get_col)\s*\(", s) and re.search(r"\$wpdb->\w+\s*\(\s*[\"'].*\$", s) and "prepare" not in s:
            add("error", rel, i, "SQL built from a variable without $wpdb->prepare()")
        if re.search(r"https?://(fonts\.googleapis|fonts\.gstatic|cdnjs|cdn\.jsdelivr|unpkg|ajax\.googleapis|code\.jquery)", s):
            add("warn", rel, i, "external CDN/font asset: bundle it locally (privacy, reliability, wordpress.org rules)")
        if re.search(r"add_(action|filter)\(\s*['\"]init['\"]", s) is None and re.search(r"\b(__|_e|esc_html__|esc_attr__)\s*\(", s) and re.search(r"^\s*(const|public \$|private \$|protected \$|static \$)", s):
            add("warn", rel, i, "translation call in a property/constant initialiser runs before init; translate lazily inside a method")
        if re.search(r"register_rest_route", s):
            window = "\n".join(lines[i - 1:i + 14])
            if "permission_callback" not in window:
                add("error", rel, i, "register_rest_route without permission_callback (use __return_true only for truly public data)")
        if re.search(r"wp_ajax_nopriv_|wp_ajax_", s):
            window = "\n".join(lines[i - 1:i + 40])
            if not re.search(r"check_ajax_referer|wp_verify_nonce", src):
                add("warn", rel, i, "AJAX handler without nonce verification anywhere in the file")

    # text domain on every i18n call
    for m in t.CALL_RE.finditer(src):
        fn = m.group(1)
        args, _ = t.split_args(src, m.end())
        idx = t.PHP_FUNCS[fn][3]
        line = src.count("\n", 0, m.start()) + 1
        if len(args) <= idx:
            add("error", rel, line, f"{fn}() is missing the text domain argument")
            continue
        dom = t.literal(args[idx])
        if dom is None:
            add("error", rel, line, f"{fn}() text domain must be a string literal (tools cannot extract variables)")
        elif domain and dom != domain:
            add("warn", rel, line, f"{fn}() uses domain '{dom}', expected '{domain}'")
        mid = t.literal(args[0])
        if mid is not None and re.search(r"%[sd]", mid) and len(re.findall(r"%[sd]", mid)) > 1 and not re.search(r"%\d\$", mid):
            add("warn", rel, line, "multiple unnumbered placeholders: use %1$s, %2$s so translators can reorder (Persian word order differs)")
        if mid is not None and re.search(r"%\d?\$?[sd]", mid) and not t.translators_comment(src, m.start()):
            add("warn", rel, line, "placeholder string without a /* translators: */ comment")


def check_css(root, rel, p, has_rtl_file):
    text = read(p)
    if re.search(r"/\*\s*RTL-checked", text):
        return
    physical = re.compile(r"(?<![\w-])(margin|padding)-(left|right)\s*:|(?<![\w-])(left|right)\s*:\s*[-\d.]|(?<![\w-])float\s*:\s*(left|right)|text-align\s*:\s*(left|right)|border-(left|right)(-\w+)?\s*:|(?<![\w-])(margin|padding)\s*:\s*[^;]*\b\d")
    def drop_symmetric(line):
        # Shorthands with 1, 2 or 3 values (and 4 values whose 2nd == 4th) are horizontally
        # symmetric, so they are RTL-safe: `margin: 0 0 .5rem` is top / left+right / bottom.
        def repl(m):
            vals = m.group(2).split()
            return "" if len(vals) != 4 or vals[1] == vals[3] else m.group(0)
        return re.sub(r"(?<![\w-])(margin|padding)\s*:\s*([^;}]+)", repl, line)

    hits = 0
    for i, line in enumerate(text.split("\n"), 1):
        if physical.search(drop_symmetric(line)) and not line.strip().startswith(("/*", "*")):
            hits += 1
            if hits <= 5:
                lvl = "info" if has_rtl_file else "warn"
                add(lvl, rel, i, "physical left/right property; use logical (margin-inline-start, padding-inline-end, text-align: start, inset-inline-start) or provide an RTL override")
    if hits > 5:
        add("info", rel, 0, f"... {hits - 5} more physical left/right declarations")


def check_classic_text(root):
    """Visible text typed straight into a PHP template cannot be translated with a .po file."""
    for p_, rel in walk(root):
        if not rel.endswith(".php") or rel.startswith(("languages/", "inc/")):
            continue
        body = read(p_)
        body = re.sub(r"<\?(?:php|=).*?(?:\?>|\Z)", " ", body, flags=re.S)
        body = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S | re.I)
        body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
        for line in re.sub(r"<[^>]+>", "\n", body).splitlines():
            text = re.sub(r"&#?\w+;", "", line).strip()
            if re.search(r"[A-Za-z؀-ۿ]{3}", text):
                add("warn", rel, 0, f"hard-coded visible text {text[:40]!r}: wrap it in esc_html_e( '...', 'domain' ) so a .po file can translate it")
                break


def check_theme(root):
    tj = os.path.join(root, "theme.json")
    is_block = os.path.isdir(os.path.join(root, "templates")) or os.path.isfile(tj)
    if os.path.isfile(tj):
        try:
            data = json.load(open(tj, encoding="utf-8"))
            if data.get("version") not in (2, 3):
                add("warn", "theme.json", 0, "theme.json 'version' should be 3 (or 2 for older WP)")
            if "$schema" not in data:
                add("info", "theme.json", 0, "add \"$schema\" for editor validation")
            fam = json.dumps(data.get("settings", {}).get("typography", {}).get("fontFamilies", []))
            if re.search(r"fonts\.(googleapis|gstatic)", fam):
                add("warn", "theme.json", 0, "font loaded from Google; bundle woff2 files with fontFace + file:./ paths")
            for ff in data.get("settings", {}).get("typography", {}).get("fontFamilies", []):
                for face in ff.get("fontFace", []):
                    for src in face.get("src", []):
                        if src.startswith("file:./") and not os.path.isfile(os.path.join(root, src[7:])):
                            add("warn", "theme.json", 0, f"font file missing: {src[7:]} (theme falls back to system fonts)")
        except ValueError as e:
            add("error", "theme.json", 0, f"invalid JSON: {e}")
    if is_block:
        for need in ("templates/index.html",):
            if not os.path.isfile(os.path.join(root, need)):
                add("error", need, 0, "block themes require templates/index.html")
        for need in ("parts/header.html", "parts/footer.html"):
            if not os.path.isfile(os.path.join(root, need)):
                add("warn", need, 0, "expected template part missing")
        # human-visible text hard-coded in templates/parts is not translatable via .po
        for p_, rel in walk(root):
            if rel.startswith(("templates/", "parts/")) and rel.endswith(".html"):
                body = re.sub(r"<!--.*?-->", "", read(p_), flags=re.S)
                text_nodes = [x.strip() for x in re.findall(r">([^<>]+)<", body) if re.search(r"[A-Za-z؀-ۿ]{3}", x)]
                if text_nodes:
                    add("warn", rel, 0, f"hard-coded visible text {text_nodes[0][:40]!r}: move to a PHP pattern with esc_html__() and reference it with <!-- wp:pattern -->; .po files cannot translate raw template text")
    elif header(read(os.path.join(root, "style.css"))[:8192], "Template"):
        pass  # a child theme inherits index.php and the other templates from its parent
    elif not os.path.isfile(os.path.join(root, "index.php")):
        add("error", "index.php", 0, "classic themes require index.php")
    if not is_block:
        check_classic_text(root)
    if not any(f in os.listdir(root) for f in ("screenshot.png", "screenshot.jpg")):
        add("info", "screenshot.png", 0, "no screenshot (1200x900) for the theme picker")


def check_i18n_files(root, kind, domain, slug):
    lang = os.path.join(root, "languages")
    pot = os.path.join(lang, f"{domain}.pot")
    base = "fa_IR" if kind == "theme" else f"{domain}-fa_IR"
    po, mo = os.path.join(lang, base + ".po"), os.path.join(lang, base + ".mo")
    for f, msg in ((pot, ".pot template"), (po, "Persian .po"), (mo, "compiled Persian .mo")):
        if not os.path.isfile(f):
            add("error", os.path.relpath(f, root), 0, f"missing {msg}: run scripts/i18n_tool.py all <dir> --lang fa_IR")
    if os.path.isfile(po):
        entries, fuzzy = t.parse_po(po)
        miss = [k for k, e in entries.items() if k in fuzzy or not (any(e["msgstr"]) if isinstance(e["msgstr"], list) else e["msgstr"])]
        if miss:
            add("error", os.path.relpath(po, root), 0, f"{len(miss)} untranslated/fuzzy Persian strings, first: {miss[0][1][:50]!r}")
        ph = re.compile(r"%(?:\d+\$)?[sdfuxXeEgGcbo]|\{[a-z_]+\}|</?[a-z][a-z0-9]*[^>]*>")
        for (ctx, mid), e in entries.items():
            forms = e["msgstr"] if isinstance(e["msgstr"], list) else [e["msgstr"]]
            for form in forms:
                if form and sorted(ph.findall(mid)) != sorted(ph.findall(form)) and not e["plural"]:
                    add("error", os.path.relpath(po, root), 0, f"placeholder/HTML mismatch between {mid[:40]!r} and its Persian translation (must contain exactly the same %s/%1$s/{{name}}/tags)")
        cat, _w = t.extract(root, domain, kind)
        missing_in_po = [k for k in cat.entries if k not in entries]
        if missing_in_po:
            add("error", os.path.relpath(po, root), 0, f"{len(missing_in_po)} strings in code are not in the .po (stale): re-run i18n_tool.py all")
        if os.path.isfile(mo) and os.path.getmtime(mo) < os.path.getmtime(po):
            add("warn", os.path.relpath(mo, root), 0, ".mo is older than .po: recompile")
        # Persian sanity: Arabic Yeh/Kaf instead of Persian ye/keheh
        txt = read(po)
        if re.search(r"msgstr[^\n]*[يك]", txt):
            add("warn", os.path.relpath(po, root), 0, "Arabic ي/ك found in Persian text: use Persian ی (U+06CC) and ک (U+06A9)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project_dir")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    a = ap.parse_args()

    root = os.path.abspath(a.project_dir)
    slug = os.path.basename(root)
    kind = t.detect_project(root)
    if not kind:
        sys.exit("error: not a plugin (header with 'Plugin Name:') or theme (style.css with 'Theme Name:')")
    domain = check_headers(root, kind, slug)

    php = shutil.which("php")
    for p, rel in walk(root):
        if rel.endswith(".php"):
            check_php(root, rel, p, domain, kind)
            if php:
                r = subprocess.run([php, "-l", p], capture_output=True, text=True)
                if r.returncode != 0:
                    add("error", rel, 0, "php -l: " + (r.stdout + r.stderr).strip().splitlines()[0])
        elif rel.endswith(".json"):
            try:
                json.load(open(p, encoding="utf-8"))
            except ValueError as e:
                add("error", rel, 0, f"invalid JSON: {e}")
        elif rel.endswith(".css") and not rel.endswith(".min.css"):
            check_css(root, rel, p, os.path.isfile(p.replace(".css", "-rtl.css")) or rel.endswith("-rtl.css") or os.path.isfile(os.path.join(os.path.dirname(p), "rtl.css")))
    if not php:
        add("info", "-", 0, "php not installed: syntax was not linted")
    if kind == "theme":
        check_theme(root)
    if not os.path.isfile(os.path.join(root, "readme.txt")):
        add("warn", "readme.txt", 0, "missing readme.txt")
    if domain:
        check_i18n_files(root, kind, domain, slug)

    order = {"error": 0, "warn": 1, "info": 2}
    findings.sort(key=lambda f: (order[f[0]], f[1], f[2]))
    for lvl, path, line, msg in findings:
        loc = f"{path}:{line}" if line else path
        print(f"[{lvl.upper():5}] {loc}: {msg}")
    counts = {k: sum(1 for f in findings if f[0] == k) for k in order}
    print(f"\n{kind} '{slug}': {counts['error']} error(s), {counts['warn']} warning(s), {counts['info']} note(s)")
    sys.exit(1 if counts["error"] or (a.strict and counts["warn"]) else 0)


if __name__ == "__main__":
    main()
