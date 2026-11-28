#!/usr/bin/env python3
"""
grade.py - an INDEPENDENT static rubric for a WordPress plugin or block theme.

It deliberately shares no code with scripts/check_project.py (the skill's own checker), so the skill is
not graded with its own ruler. The same rubric is applied unchanged to the "before" and "after" builds.
Each check is pass / fail / na. Score = pass / (pass + fail).

Usage:
    python benchmarks/grade.py <project_dir> --kind plugin|theme [--zip-dir DIR] [--lint results/lint_x.jsonl] [--json out.json]
"""
import argparse
import gettext
import glob
import json
import os
import re
import sys

I18N = ["__", "_e", "_x", "_ex", "_n", "_nx", "esc_html__", "esc_attr__", "esc_html_e", "esc_attr_e", "esc_html_x", "esc_attr_x"]
DOMAIN_POS = {"__": 1, "_e": 1, "esc_html__": 1, "esc_attr__": 1, "esc_html_e": 1, "esc_attr_e": 1,
              "_x": 2, "_ex": 2, "esc_html_x": 2, "esc_attr_x": 2, "_n": 3, "_nx": 4}
SKIP = {"node_modules", "vendor", ".git", "dist", "languages"}


def rd(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def files(root, exts):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in sorted(fn):
            if f.endswith(exts):
                p = os.path.join(dp, f)
                yield p, os.path.relpath(p, root).replace(os.sep, "/")


def split_args(src, i):
    """Arguments of a PHP call whose '(' is at src[i-1]."""
    args, depth, cur, n = [], 0, "", len(src)
    while i < n:
        c = src[i]
        if c in "'\"":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            cur += src[i:j + 1]
            i = j + 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                args.append(cur.strip())
                return args
            depth -= 1
        elif c == "," and depth == 0:
            args.append(cur.strip())
            cur = ""
            i += 1
            continue
        cur += c
        i += 1
    return args


def i18n_calls(root):
    pat = re.compile(r"(?<![\w$>:])(" + "|".join(sorted(map(re.escape, I18N), key=len, reverse=True)) + r")\s*\(")
    for p, rel in files(root, (".php",)):
        src = rd(p)
        for m in pat.finditer(src):
            yield rel, m.group(1), split_args(src, m.end()), src, m.start()


def lit(a):
    if len(a) >= 2 and a[0] == a[-1] and a[0] in "'\"":
        return a[1:-1].replace("\\'", "'").replace('\\"', '"')
    return None


def header(text, field):
    m = re.search(r"^[ \t/*#@]*" + re.escape(field) + r":[ \t]*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def parse_po(path):
    """Tiny .po reader: returns list of (msgctxt, msgid, msgstr)."""
    out, cur, field = [], {}, None
    def flush():
        if "msgid" in cur and cur["msgid"] != "":
            out.append((cur.get("msgctxt"), cur["msgid"], cur.get("msgstr", "")))
    for line in rd(path).splitlines():
        if not line.strip():
            flush(); cur, field = {}, None
            continue
        if line.startswith("#"):
            continue
        m = re.match(r'(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s+"(.*)"$', line)
        if m:
            k = m.group(1)
            if k in ("msgctxt", "msgid") and "msgstr" in cur:
                flush(); cur = {}
            k = "msgstr" if k.startswith("msgstr") and k != "msgstr" and "msgstr" not in cur else k
            cur[k] = m.group(2).replace('\\"', '"').replace("\\n", "\n")
            field = k
        elif line.startswith('"') and field:
            cur[field] += line.strip()[1:-1].replace('\\"', '"').replace("\\n", "\n")
    flush()
    return out


class R:
    def __init__(self):
        self.c = {}

    def add(self, cid, status, detail=""):
        self.c[cid] = {"status": status, "detail": detail}


def grade(root, kind, zip_dir, lint_file):
    r = R()
    slug = os.path.basename(root.rstrip("/\\"))
    php = list(files(root, (".php",)))
    css = list(files(root, (".css",)))
    main_text = ""
    if kind == "plugin":
        mf = next((f for f in sorted(os.listdir(root)) if f.endswith(".php") and "Plugin Name:" in rd(os.path.join(root, f))[:8192]), None)
        main_text = rd(os.path.join(root, mf))[:8192] if mf else ""
        need = ["Plugin Name", "Description", "Version", "Requires at least", "Requires PHP", "License", "Text Domain", "Domain Path"]
    else:
        main_text = rd(os.path.join(root, "style.css"))[:8192] if os.path.isfile(os.path.join(root, "style.css")) else ""
        need = ["Theme Name", "Description", "Version", "Requires at least", "Requires PHP", "License", "Text Domain"]
    miss = [f for f in need if not header(main_text, f)]
    r.add("C01_headers_complete", "pass" if not miss else "fail", "missing: " + ", ".join(miss) if miss else "")
    td = header(main_text, "Text Domain")
    r.add("C02_text_domain_equals_folder", "pass" if td == slug else "fail", f"{td!r} vs {slug!r}")

    # --- i18n source quality
    bad, strings, total = [], set(), 0
    for rel, fn, args, src, pos in i18n_calls(root):
        total += 1
        di = DOMAIN_POS[fn]
        if len(args) <= di or lit(args[di]) != slug:
            if len(args) > di and lit(args[di]) is None:
                bad.append(f"{rel}: {fn}() domain not literal")
            elif len(args) > di:
                bad.append(f"{rel}: {fn}() domain {lit(args[di])!r}")
            else:
                bad.append(f"{rel}: {fn}() no domain")
            continue
        mid = lit(args[0])
        if mid is not None:
            strings.add(mid)
    r.add("C03_i18n_calls_use_literal_slug_domain", "pass" if not bad and total else "fail", f"{total} calls; problems: {bad[:3]}")
    concat = 0
    for p, rel in php:
        s = rd(p)
        concat += len(re.findall(r"\b(?:esc_html__|esc_attr__|__)\s*\([^;]*?\)\s*\.\s*(?:\$|__|esc_)", s))
    r.add("C04_no_sentence_concatenation", "pass" if not concat else "fail", f"{concat} concatenated i18n calls")

    # --- translation artifacts
    lang = os.path.join(root, "languages")
    pot = os.path.join(lang, f"{slug}.pot")
    base = "fa_IR" if kind == "theme" else f"{slug}-fa_IR"
    po, mo = os.path.join(lang, base + ".po"), os.path.join(lang, base + ".mo")
    r.add("C05_pot_template_shipped", "pass" if os.path.isfile(pot) else "fail", os.path.relpath(pot, root))
    r.add("C06_persian_po_shipped", "pass" if os.path.isfile(po) else "fail", os.path.relpath(po, root))
    cov = None
    if os.path.isfile(mo):
        try:
            with open(mo, "rb") as fh:
                t = gettext.GNUTranslations(fh)
            cat = {k.split("")[-1] for k in t._catalog if isinstance(k, str) and k}  # contextual keys are "ctxmsgid"
            hit = [s for s in strings if s in cat]
            cov = (len(hit), len(strings))
            r.add("C07_mo_compiled_and_loads", "pass", f"{len(cat)} entries")
            r.add("C08_mo_covers_source_strings", "pass" if strings and len(hit) / len(strings) >= 0.95 else "fail", f"{len(hit)}/{len(strings)} source strings are in the .mo")
        except Exception as e:  # noqa: BLE001
            r.add("C07_mo_compiled_and_loads", "fail", f"invalid .mo: {e}")
            r.add("C08_mo_covers_source_strings", "fail", "no usable .mo")
    else:
        r.add("C07_mo_compiled_and_loads", "fail", "no .mo (WordPress only loads .mo, a .po alone translates nothing)")
        r.add("C08_mo_covers_source_strings", "fail", f"0/{len(strings)}")
    if os.path.isfile(po):
        ents = parse_po(po)
        txt = rd(po)
        arabic = len(re.findall(r'msgstr[^\n]*[يك]', txt))
        spaced = len(re.findall(r"(?<![؀-ۿ])(?:نمی|می) [؀-ۿ]", txt))
        r.add("C09_persian_orthography", "pass" if not arabic and not spaced else "fail", f"Arabic ي/ك: {arabic}; missing half-space after می: {spaced}")
        ph = re.compile(r"%(?:\d+\$)?[sdf]|<[^>]+>")
        badph = [i for c, i, s in ents if s and sorted(ph.findall(i)) != sorted(ph.findall(s))]
        r.add("C10_po_placeholders_preserved", "pass" if not badph else "fail", str(badph[:2]))
        empty = [i for c, i, s in ents if not s]
        r.add("C10b_no_untranslated_entries", "pass" if not empty else "fail", f"{len(empty)} empty")
    else:
        for k in ("C09_persian_orthography", "C10_po_placeholders_preserved", "C10b_no_untranslated_entries"):
            r.add(k, "fail", "no .po")

    # --- RTL
    phys = []
    for p, rel in css:
        for i, line in enumerate(rd(p).splitlines(), 1):
            l = line.strip()
            if l.startswith(("/*", "*", "//")):
                continue
            if re.search(r"(?<![\w-])(margin|padding|border)-(left|right)\b|(?<![\w-])(left|right)\s*:\s*[-\d.]|float\s*:\s*(left|right)|text-align\s*:\s*(left|right)", l):
                phys.append(f"{rel}:{i}")
            m = re.search(r"(?<![\w-])(margin|padding)\s*:\s*([^;}]+)", l)
            if m and len(m.group(2).split()) == 4 and m.group(2).split()[1] != m.group(2).split()[3]:
                phys.append(f"{rel}:{i}")
    if kind == "theme":
        for p, rel in files(root, (".html", ".php", ".json")):
            if re.search(r'"(textAlign|justifyContent)"\s*:\s*"(left|right)"', rd(p)):
                phys.append(rel)
    r.add("C11_no_physical_left_right", "pass" if not phys else "fail", f"{len(phys)}: {phys[:3]}")
    ls = []
    for p, rel in css:
        if re.search(r"letter-spacing\s*:\s*(?!0|normal|inherit)", rd(p)):
            ls.append(rel)
    tj = os.path.join(root, "theme.json")
    if os.path.isfile(tj) and re.search(r'"letterSpacing"\s*:\s*"(?!0|normal)', rd(tj)):
        ls.append("theme.json")
    r.add("C12_no_letter_spacing", "pass" if not ls else "fail", str(ls))

    # --- delivery hygiene
    ext = []
    for p, rel in files(root, (".php", ".css", ".json", ".js", ".html")):
        if re.search(r"fonts\.googleapis|fonts\.gstatic|cdnjs\.|cdn\.jsdelivr|unpkg\.com|ajax\.googleapis", rd(p)):
            ext.append(rel)
    r.add("C13_no_third_party_cdn_or_fonts", "pass" if not ext else "fail", str(ext))
    z = None
    if zip_dir and os.path.isdir(zip_dir):
        zs = glob.glob(os.path.join(zip_dir, f"{slug}-*.zip"))
        if zs:
            import zipfile
            names = zipfile.ZipFile(zs[0]).namelist()
            roots = {n.split("/")[0] for n in names}
            z = roots == {slug} and any(n.endswith(".mo") for n in names)
            r.add("C14_installable_zip_with_slug_root", "pass" if z else "fail", f"{os.path.basename(zs[0])}: roots={sorted(roots)}")
    if z is None:
        r.add("C14_installable_zip_with_slug_root", "fail", "no zip delivered (prompt asked for an installable zip)")
    rm = os.path.join(root, "readme.txt")
    ok = os.path.isfile(rm)
    detail = "readme.txt"
    if ok and kind == "plugin":
        v, st = header(main_text, "Version"), header(rd(rm), "Stable tag")
        ok = v == st
        detail = f"Version {v} vs Stable tag {st}"
    r.add("C15_readme_present_and_versions_agree", "pass" if ok else "fail", detail)
    nolint = True
    if lint_file and os.path.isfile(lint_file):
        rows = [json.loads(x) for x in rd(lint_file).splitlines() if x.startswith("{")]
        bad = [x["file"] for x in rows if not x["ok"]]
        r.add("C16_php_parses_on_7.4", "pass" if rows and not bad else "fail", f"{len(rows) - len(bad)}/{len(rows)} files parse")
    else:
        r.add("C16_php_parses_on_7.4", "na", "no lint results supplied")
    unguarded = []
    for p, rel in php:
        s = rd(p)
        if rel.endswith("uninstall.php") or rel.startswith("languages/"):
            continue
        if re.search(r"^\s*(?:final\s+|abstract\s+)?(?:class|function|trait|interface)\s|add_action\(|add_filter\(|register_|add_shortcode\(", s, re.M) and not re.search(r"ABSPATH", s):
            unguarded.append(rel)
    r.add("C17_abspath_guard_everywhere", "pass" if not unguarded else "fail", str(unguarded))
    dbg = []
    for p, rel in files(root, (".php", ".js")):
        if re.search(r"\b(var_dump|print_r|console\.log|error_log|dd)\s*\(", rd(p)):
            dbg.append(rel)
    r.add("C18_no_debug_code", "pass" if not dbg else "fail", str(dbg))

    # --- security (code level)
    unesc = []
    allow = re.compile(r"esc_(html|attr|url|js|textarea)|wp_kses|absint|\(int\)|intval|selected\(|checked\(|disabled\(|submit_button|settings_fields|do_settings|wp_nonce_field|print_render_attribute_string|get_block_wrapper_attributes|wp_json_encode|number_format|do_blocks|render_block|the_content")
    for p, rel in php:
        if rel.startswith("patterns/") and "<!--" in rd(p):
            pass
        for i, line in enumerate(rd(p).splitlines(), 1):
            l = line.strip()
            if l.startswith(("//", "*", "/*", "#")):
                continue
            if re.search(r"\b(echo|print)\s+(\$|[a-z_]+\s*\()|\bprintf\s*\(.*?,\s*\$|<\?=\s*\$", l) and not allow.search(l):
                unesc.append(f"{rel}:{i}")
    r.add("C19_output_escaped", "pass" if not unesc else "fail", f"{len(unesc)}: {unesc[:3]}")
    sg = []
    for p, rel in php:
        for i, line in enumerate(rd(p).splitlines(), 1):
            if re.search(r"\$_(GET|POST|REQUEST|COOKIE)\b", line):
                l = re.sub(r"(isset|empty)\s*\(\s*\$_[A-Z]+\[[^\]]*\]\s*\)", "", line)
                if re.search(r"\$_(GET|POST|REQUEST|COOKIE)\b", l) and not re.search(r"sanitize_|absint|intval|\(int\)|wp_verify_nonce|esc_|check_admin_referer|check_ajax_referer", l):
                    sg.append(f"{rel}:{i}")
    r.add("C20_superglobals_sanitised", "pass" if not sg else "fail", str(sg[:3]))
    if kind == "plugin":
        gaps = []
        for p, rel in php:
            s = rd(p)
            writes = re.search(r"\$_(POST|REQUEST)\[", s) or re.search(r"wp_ajax_|admin_post_", s)
            if writes and not (re.search(r"wp_verify_nonce|check_admin_referer|check_ajax_referer", s) and re.search(r"current_user_can", s)):
                gaps.append(rel)
        r.add("C21_state_changes_have_nonce_and_capability", "pass" if not gaps else "fail", str(gaps))
        rest = []
        for p, rel in php:
            s = rd(p)
            for m in re.finditer(r"register_rest_route\s*\(", s):
                if "permission_callback" not in s[m.start():m.start() + 900]:
                    rest.append(rel)
        r.add("C22_rest_routes_declare_permission_callback", "pass" if not rest else "fail", str(rest))
        sql = []
        for p, rel in php:
            for m in re.finditer(r"\$wpdb->(query|get_results|get_row|get_var|get_col)\s*\(([^;]*);", rd(p)):
                if "prepare" not in m.group(2) and "$" in m.group(2):
                    sql.append(rel)
        r.add("C23_sql_prepared", "pass" if not sql else "fail", str(sql))
        un = os.path.join(root, "uninstall.php")
        opts = set()
        for p, rel in php:
            if rel.endswith("uninstall.php"):
                continue
            s = rd(p)
            opts |= set(re.findall(r"register_setting\s*\(\s*[^,]+,\s*(?:self::OPTION|'([a-z0-9_]+)')", s))
            opts |= set(re.findall(r"(?:add|update|get)_option\s*\(\s*'([a-z0-9_]+)'", s))
            opts |= set(re.findall(r"const\s+OPTION\s*=\s*'([a-z0-9_]+)'", s))
        opts.discard("")
        opts = {o for o in opts if not o.startswith(("date_", "time_", "blog"))}
        if os.path.isfile(un):
            u = rd(un)
            missing = sorted(o for o in opts if o not in u)
            r.add("C24_uninstall_removes_options", "pass" if "WP_UNINSTALL_PLUGIN" in u and not missing else "fail", f"options {sorted(opts)}; missing {missing}")
        else:
            r.add("C24_uninstall_removes_options", "fail", "no uninstall.php")
    else:
        for k in ("C21_state_changes_have_nonce_and_capability", "C22_rest_routes_declare_permission_callback", "C23_sql_prepared", "C24_uninstall_removes_options"):
            r.add(k, "na", "plugin only")

    # --- theme-only
    if kind == "theme":
        okj, why = False, ""
        try:
            data = json.loads(rd(tj))
            okj = data.get("version") in (2, 3) and "$schema" in data
            why = f"version={data.get('version')}, $schema={'$schema' in data}"
        except Exception as e:  # noqa: BLE001
            why = str(e)
        r.add("T01_theme_json_valid_versioned_schema", "pass" if okj else "fail", why)
        r.add("T02_block_theme_required_files", "pass" if all(os.path.isfile(os.path.join(root, f)) for f in ("templates/index.html", "parts/header.html", "parts/footer.html", "style.css")) else "fail")
        hard = []
        for p, rel in files(root, (".html",)):
            if rel.startswith(("templates/", "parts/")):
                body = re.sub(r"<!--.*?-->", "", rd(p), flags=re.S)
                for t in re.findall(r">([^<>]+)<", body):
                    if re.search(r"[A-Za-z؀-ۿ]{3}", t):
                        hard.append(f"{rel}: {t.strip()[:30]!r}")
        r.add("T03_no_hardcoded_text_in_templates", "pass" if not hard else "fail", str(hard[:3]))
        font_ok, fd = False, "no @font-face in theme.json"
        try:
            ffs = [f for ff in data["settings"]["typography"]["fontFamilies"] for f in ff.get("fontFace", [])]
            srcs = [s for f in ffs for s in f.get("src", [])]
            ok_files = [s for s in srcs if s.startswith("file:./") and os.path.isfile(os.path.join(root, s[7:]))]
            lic = any(os.path.basename(x).lower().startswith(("ofl", "license", "licence")) for x in glob.glob(os.path.join(root, "assets", "fonts", "*")))
            font_ok = bool(ok_files) and lic
            fd = f"font files referenced and present: {len(ok_files)}; licence file: {lic}"
        except Exception:  # noqa: BLE001
            pass
        r.add("T04_persian_font_bundled_with_licence", "pass" if font_ok else "fail", fd)
        ctx_ok = os.path.isfile(pot) and "msgctxt \"Color name\"" in rd(pot)
        r.add("T05_theme_json_names_extracted_to_pot", "pass" if ctx_ok else "fail")
        tags = (header(main_text, "Tags") or "")
        r.add("T06_tags_rtl_and_translation_ready", "pass" if "rtl-language-support" in tags and "translation-ready" in tags else "fail", tags)
        hdr_ok = all(re.search(r"^\s*\*?\s*Title:", rd(p), re.M) for p, rel in php if rel.startswith("patterns/"))
        pat_dom = all(("Slug: " + slug + "/") in rd(p) for p, rel in php if rel.startswith("patterns/"))
        r.add("T07_patterns_have_titles_and_namespaced_slugs", "pass" if hdr_ok and pat_dom else "fail")
        lh = re.search(r'"lineHeight"\s*:\s*"?([0-9.]+)', rd(tj) if os.path.isfile(tj) else "")
        r.add("T08_persian_line_height_ge_1.7", "pass" if lh and float(lh.group(1)) >= 1.7 else "fail", lh.group(1) if lh else "none")
    else:
        for k in ("T01_theme_json_valid_versioned_schema", "T02_block_theme_required_files", "T03_no_hardcoded_text_in_templates",
                  "T04_persian_font_bundled_with_licence", "T05_theme_json_names_extracted_to_pot",
                  "T06_tags_rtl_and_translation_ready", "T07_patterns_have_titles_and_namespaced_slugs", "T08_persian_line_height_ge_1.7"):
            r.add(k, "na", "theme only")

    p_ = sum(1 for v in r.c.values() if v["status"] == "pass")
    f_ = sum(1 for v in r.c.values() if v["status"] == "fail")
    return {"project": slug, "kind": kind, "pass": p_, "fail": f_, "score": round(100 * p_ / max(1, p_ + f_)), "checks": r.c}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--kind", choices=["plugin", "theme"], required=True)
    ap.add_argument("--zip-dir")
    ap.add_argument("--lint")
    ap.add_argument("--json")
    a = ap.parse_args()
    res = grade(os.path.abspath(a.project_dir), a.kind, a.zip_dir, a.lint)
    for k, v in res["checks"].items():
        if v["status"] != "na":
            print(f"{v['status'].upper():4} {k}  {v['detail'][:110]}")
    print(f"\n{res['project']} ({a.kind}): {res['pass']} pass / {res['fail']} fail = {res['score']}%")
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
