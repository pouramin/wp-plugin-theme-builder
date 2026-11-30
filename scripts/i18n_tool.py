#!/usr/bin/env python3
"""
i18n_tool.py - dependency-free gettext workflow for WordPress plugins and themes.

Why this exists: `wp i18n make-pot` is the standard tool, but agents often run where
WP-CLI is not installed. This script covers the whole English -> Persian loop with
only the Python standard library:

    pot     extract translatable strings -> languages/<domain>.pot
    po      create or merge languages/<lang>.po from the .pot (keeps existing
            translations, seeds new ones from a glossary JSON)
    mo      compile every languages/*.po to .mo (what WordPress actually loads)
    status  list untranslated strings so the agent can translate them
    all     pot + po + mo for the given languages

Usage:
    python3 i18n_tool.py all   <project_dir> --lang fa_IR [--glossary ../assets/fa-glossary.json]
    python3 i18n_tool.py status <project_dir> --lang fa_IR

File naming follows what WordPress loads:
    plugin: languages/<domain>-<locale>.mo   (load_plugin_textdomain)
    theme : languages/<locale>.mo            (load_theme_textdomain)
"""
import argparse
import json
import os
import re
import struct
import sys
from collections import OrderedDict

SKIP_DIRS = {"node_modules", "vendor", ".git", "build", "dist", "languages", "tests", "bin"}

# function name -> positions of (msgid, plural, context, domain); None = not present.
PHP_FUNCS = {
    "__": (0, None, None, 1), "_e": (0, None, None, 1),
    "esc_html__": (0, None, None, 1), "esc_attr__": (0, None, None, 1),
    "esc_html_e": (0, None, None, 1), "esc_attr_e": (0, None, None, 1),
    "_x": (0, None, 1, 2), "_ex": (0, None, 1, 2),
    "esc_html_x": (0, None, 1, 2), "esc_attr_x": (0, None, 1, 2),
    "_n": (0, 1, None, 3), "_nx": (0, 1, 3, 4),
}
CALL_RE = re.compile(r"(?<![\w$>:])(" + "|".join(sorted(map(re.escape, PHP_FUNCS), key=len, reverse=True)) + r")\s*\(")


# ----------------------------------------------------------------------------- parsing helpers
def split_args(src, pos):
    """Parse call arguments starting right after '('. Returns (args, end_pos)."""
    args, depth, cur, i, n = [], 0, [], pos, len(src)
    while i < n:
        ch = src[i]
        if ch in "'\"":
            j = i + 1
            while j < n and src[j] != ch:
                j += 2 if src[j] == "\\" else 1
            cur.append(src[i:j + 1])
            i = j + 1
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            if depth == 0:
                args.append("".join(cur).strip())
                return args, i
            depth -= 1
        elif ch == "," and depth == 0:
            args.append("".join(cur).strip())
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    return args, n


def literal(arg):
    """Return the decoded string if arg is exactly one quoted literal, else None."""
    if len(arg) >= 2 and arg[0] == arg[-1] and arg[0] in "'\"":
        body = arg[1:-1]
        if arg[0] == "'":
            return re.sub(r"\\([\\'])", r"\1", body)
        return (body.replace('\\"', '"').replace("\\n", "\n").replace("\\t", "\t").replace("\\\\", "\\"))
    return None


def translators_comment(src, call_start):
    """Find a `/* translators: ... */` comment directly above the call's line."""
    line_start = src.rfind("\n", 0, call_start) + 1
    pat = r"/\*\s*translators:((?:(?!\*/).)*)\*/\s*$"
    before = src[max(0, line_start - 600):line_start].rstrip()
    m = re.search(pat, before, re.S)
    if m:
        return " ".join(m.group(1).split())
    # comment on same line, before the call
    m = re.search(pat, src[line_start:call_start], re.S)
    return " ".join(m.group(1).split()) if m else None


class Catalog:
    def __init__(self):
        self.entries = OrderedDict()  # (ctx, msgid) -> dict

    def add(self, msgid, plural=None, ctx=None, ref=None, comment=None):
        if not msgid:
            return
        e = self.entries.setdefault((ctx, msgid), {"plural": plural, "refs": [], "comments": []})
        if plural and not e["plural"]:
            e["plural"] = plural
        if ref and ref not in e["refs"]:
            e["refs"].append(ref)
        if comment and comment not in e["comments"]:
            e["comments"].append(comment)


def scan_source(path, rel, domain, cat, warnings):
    try:
        src = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return
    for m in CALL_RE.finditer(src):
        fn = m.group(1)
        id_i, pl_i, cx_i, dom_i = PHP_FUNCS[fn]
        args, _ = split_args(src, m.end())
        if len(args) <= dom_i:
            continue
        dom = literal(args[dom_i])
        if dom != domain:
            continue  # other domains (core, other plugins) are not ours
        msgid = literal(args[id_i])
        line = src.count("\n", 0, m.start()) + 1
        if msgid is None:
            warnings.append(f"{rel}:{line}: {fn}() first argument is not a plain string literal; cannot be extracted")
            continue
        plural = literal(args[pl_i]) if pl_i is not None else None
        ctx = literal(args[cx_i]) if cx_i is not None else None
        cat.add(msgid, plural, ctx, f"{rel}:{line}", translators_comment(src, m.start()))


# theme.json paths WordPress translates (see wp-includes/theme-i18n.json): path -> context
THEME_JSON_PATHS = [
    (("settings", "color", "palette"), "name", "Color name"),
    (("settings", "color", "gradients"), "name", "Gradient name"),
    (("settings", "color", "duotone"), "name", "Duotone name"),
    (("settings", "typography", "fontSizes"), "name", "Font size name"),
    (("settings", "typography", "fontFamilies"), "name", "Font family name"),
    (("settings", "spacing", "spacingSizes"), "name", "Space size name"),
    (("customTemplates",), "title", "Custom template name"),
    (("templateParts",), "title", "Template part name"),
]


def scan_theme_json(path, rel, cat):
    try:
        data = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return
    for keys, field, ctx in THEME_JSON_PATHS:
        node = data
        for k in keys:
            node = node.get(k) if isinstance(node, dict) else None
        if isinstance(node, list):
            for item in node:
                if isinstance(item, dict) and isinstance(item.get(field), str):
                    cat.add(item[field], None, ctx, rel)
    # style variations carry their own title
    if "/styles/" in "/" + rel and isinstance(data.get("title"), str):
        cat.add(data["title"], None, "Style variation name", rel)


def scan_block_json(path, rel, cat):
    try:
        data = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return
    if not isinstance(data, dict) or "name" not in data:
        return
    for field, ctx in (("title", "block title"), ("description", "block description")):
        if isinstance(data.get(field), str):
            cat.add(data[field], None, ctx, rel)
    for kw in data.get("keywords", []) or []:
        if isinstance(kw, str):
            cat.add(kw, None, "block keyword", rel)


def scan_headers(root, cat, kind):
    """Plugin/theme/pattern headers WordPress translates through the text domain."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS - {"languages"} and d != "languages"]
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            if kind == "plugin" and fn.endswith(".php") and os.path.dirname(rel) == "":
                head = open(p, encoding="utf-8", errors="replace").read(8192)
                if "Plugin Name:" in head:
                    for field in ("Plugin Name", "Description"):
                        m = re.search(r"^[ \t/*#@]*" + field + r":\s*(.+)$", head, re.M)
                        if m:
                            cat.add(m.group(1).strip(), None, None, rel)
            if kind == "theme" and fn == "style.css" and os.path.dirname(rel) == "":
                head = open(p, encoding="utf-8", errors="replace").read(8192)
                for field in ("Theme Name", "Description"):
                    m = re.search(r"^[ \t*]*" + field + r":\s*(.+)$", head, re.M)
                    if m:
                        cat.add(m.group(1).strip(), None, None, rel)
            if kind == "theme" and rel.startswith("patterns" + os.sep) and fn.endswith(".php"):
                head = open(p, encoding="utf-8", errors="replace").read(4096)
                for field, ctx in (("Title", "Pattern title"), ("Description", "Pattern description")):
                    m = re.search(r"^[ \t*]*" + field + r":\s*(.+)$", head, re.M)
                    if m:
                        cat.add(m.group(1).strip(), None, ctx, rel)


def detect_project(root):
    style = os.path.join(root, "style.css")
    if os.path.isfile(style) and "Theme Name:" in open(style, encoding="utf-8", errors="replace").read(8192):
        return "theme"
    for fn in os.listdir(root):
        if fn.endswith(".php"):
            if "Plugin Name:" in open(os.path.join(root, fn), encoding="utf-8", errors="replace").read(8192):
                return "plugin"
    return None


def detect_domain(root, kind):
    pattern = r"Text Domain:\s*([A-Za-z0-9_-]+)"
    if kind == "theme":
        return (re.search(pattern, open(os.path.join(root, "style.css"), encoding="utf-8").read(8192)) or [None, None])[1]
    for fn in os.listdir(root):
        if fn.endswith(".php"):
            m = re.search(pattern, open(os.path.join(root, fn), encoding="utf-8", errors="replace").read(8192))
            if m:
                return m.group(1)
    return None


def extract(root, domain, kind):
    cat, warnings = Catalog(), []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if fn.endswith(".php") or (fn.endswith(".js") and not fn.endswith(".min.js")):
                scan_source(p, rel, domain, cat, warnings)
            elif fn == "theme.json" or (fn.endswith(".json") and rel.startswith("styles/")):
                scan_theme_json(p, rel, cat)
            elif fn == "block.json":
                scan_block_json(p, rel, cat)
    scan_headers(root, cat, kind)
    return cat, warnings


# ----------------------------------------------------------------------------- PO/POT IO
def po_quote(s):
    s = s.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t")
    if "\n" in s:
        parts = s.split("\n")
        lines = ['""'] + ['"' + p + ("\\n" if i < len(parts) - 1 else "") + '"' for i, p in enumerate(parts) if not (i == len(parts) - 1 and p == "")]
        return "\n".join(lines)
    return '"' + s + '"'


def header_block(project_name, lang=None):
    h = [
        f"Project-Id-Version: {project_name}",
        "MIME-Version: 1.0",
        "Content-Type: text/plain; charset=UTF-8",
        "Content-Transfer-Encoding: 8bit",
    ]
    if lang:
        h += [f"Language: {lang}", "Plural-Forms: nplurals=2; plural=(n > 1);"]
    else:
        h += ["Plural-Forms: nplurals=INTEGER; plural=EXPRESSION;"]
    h.append("X-Generator: wp-plugin-theme-builder i18n_tool")
    return 'msgid ""\nmsgstr ""\n' + "".join('"' + x + '\\n"\n' for x in h) + "\n"


def write_entries(path, cat, project_name, lang=None, translations=None, with_refs=True):
    translations = translations or {}
    out = [header_block(project_name, lang)]
    for (ctx, msgid), e in cat.entries.items():
        for c in e["comments"]:
            out.append(f"#. translators: {c}\n")
        if with_refs and e["refs"]:
            out.append("#: " + " ".join(e["refs"][:6]) + "\n")
        if ctx is not None:
            out.append(f"msgctxt {po_quote(ctx)}\n")
        out.append(f"msgid {po_quote(msgid)}\n")
        tr = translations.get((ctx, msgid))
        if e["plural"]:
            out.append(f"msgid_plural {po_quote(e['plural'])}\n")
            forms = tr if isinstance(tr, list) else [""] * 2
            for i, f in enumerate(forms):
                out.append(f"msgstr[{i}] {po_quote(f)}\n")
        else:
            out.append(f"msgstr {po_quote(tr if isinstance(tr, str) else '')}\n")
        out.append("\n")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(out))


def unquote(s):
    return re.sub(r'\\(["\\nt])', lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), s)


def parse_po_full(path):
    """Return (entries, fuzzy_keys, header). entries: (ctx, msgid) -> {'plural', 'msgstr': str|list}."""
    entries, fuzzy, header = OrderedDict(), set(), ""
    state = {"cur": {}, "field": None, "flags": []}

    def flush():
        nonlocal header
        cur = state["cur"]
        if "msgid" in cur:
            if cur["msgid"] == "" and "msgctxt" not in cur:
                header = cur.get("msgstr", "")
            else:
                key = (cur.get("msgctxt"), cur["msgid"])
                if "msgid_plural" in cur:
                    forms = cur.get("msgstrs", {})
                    entries[key] = {"plural": cur["msgid_plural"], "msgstr": [forms[k] for k in sorted(forms)] or ["", ""]}
                else:
                    entries[key] = {"plural": None, "msgstr": cur.get("msgstr", "")}
                if "fuzzy" in state["flags"]:
                    fuzzy.add(key)
        state["cur"], state["field"], state["flags"] = {}, None, []

    started = lambda: "msgstr" in state["cur"] or "msgstrs" in state["cur"]
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if not line.strip():
                flush()
                continue
            if line.startswith("#"):
                if started():
                    flush()
                if line.startswith("#,"):
                    state["flags"] = [x.strip() for x in line[2:].split(",")]
                continue
            m = re.match(r'(msgctxt|msgid_plural|msgid|msgstr)(?:\[(\d+)\])?\s+"(.*)"\s*$', line)
            if m:
                kind, idx, val = m.group(1), m.group(2), unquote(m.group(3))
                cur = state["cur"]
                if kind in ("msgctxt", "msgid") and started():
                    flush()
                    cur = state["cur"]
                if kind == "msgstr":
                    if idx is None:
                        cur["msgstr"] = val
                        state["field"] = ("msgstr", None)
                    else:
                        cur.setdefault("msgstrs", {})[int(idx)] = val
                        state["field"] = ("msgstrs", int(idx))
                else:
                    cur[kind] = val
                    state["field"] = (kind, None)
                continue
            if line.lstrip().startswith('"') and state["field"]:
                piece = unquote(line.strip()[1:-1])
                name, idx = state["field"]
                cur = state["cur"]
                if idx is None:
                    cur[name] = cur.get(name, "") + piece
                else:
                    cur[name][idx] += piece
    flush()
    return entries, fuzzy, header


def parse_po(path):
    entries, fuzzy, _h = parse_po_full(path)
    return entries, fuzzy


def load_glossary(path):
    if not path or not os.path.isfile(path):
        return {}
    raw = json.load(open(path, encoding="utf-8"))
    out = {}
    for k, v in raw.items():
        if k.startswith("_"):
            continue
        if "\u0004" in k:
            ctx, mid = k.split("\u0004", 1)
            out[(ctx, mid)] = v
        else:
            out[(None, k)] = v
    return out


# ----------------------------------------------------------------------------- MO compile
def compile_mo(po_path, mo_path):
    entries, fuzzy, header = parse_po_full(po_path)
    msgs = {}
    for (ctx, msgid), e in entries.items():
        if (ctx, msgid) in fuzzy:
            continue
        if e["plural"]:
            forms = e["msgstr"]
            if not any(forms):
                continue
            key = (ctx + "\x04" if ctx is not None else "") + msgid + "\x00" + e["plural"]
            msgs[key.encode("utf-8")] = "\x00".join(forms).encode("utf-8")
        else:
            if not e["msgstr"]:
                continue
            key = (ctx + "\x04" if ctx is not None else "") + msgid
            msgs[key.encode("utf-8")] = e["msgstr"].encode("utf-8")
    msgs[b""] = header.encode("utf-8")

    keys = sorted(msgs)
    n = len(keys)
    ids, strs = b"", b""
    offsets = []
    for k in keys:
        offsets.append((len(ids), len(k), len(strs), len(msgs[k])))
        ids += k + b"\x00"
        strs += msgs[k] + b"\x00"
    keystart = 7 * 4 + 16 * n
    valuestart = keystart + len(ids)
    koffsets, voffsets = [], []
    for o1, l1, o2, l2 in offsets:
        koffsets += [l1, o1 + keystart]
        voffsets += [l2, o2 + valuestart]
    data = struct.pack("Iiiiiii", 0x950412DE, 0, n, 7 * 4, 7 * 4 + n * 8, 0, 0)
    data += struct.pack("%di" % len(koffsets), *koffsets) + struct.pack("%di" % len(voffsets), *voffsets)
    data += ids + strs
    with open(mo_path, "wb") as fh:
        fh.write(data)
    return n - 1


# ----------------------------------------------------------------------------- commands
def paths_for(root, kind, domain, lang):
    lang_dir = os.path.join(root, "languages")
    pot = os.path.join(lang_dir, f"{domain}.pot")
    base = f"{lang}" if kind == "theme" else f"{domain}-{lang}"
    return lang_dir, pot, os.path.join(lang_dir, base + ".po"), os.path.join(lang_dir, base + ".mo")


def cmd_pot(root, kind, domain):
    cat, warnings = extract(root, domain, kind)
    lang_dir = os.path.join(root, "languages")
    os.makedirs(lang_dir, exist_ok=True)
    pot = os.path.join(lang_dir, f"{domain}.pot")
    write_entries(pot, cat, domain)
    for w in warnings:
        print("WARN", w)
    print(f"pot: {len(cat.entries)} strings -> {os.path.relpath(pot, root)}")
    return cat


def cmd_po(root, kind, domain, lang, glossary_path):
    cat, _ = extract(root, domain, kind)
    lang_dir, pot, po, _mo = paths_for(root, kind, domain, lang)
    os.makedirs(lang_dir, exist_ok=True)
    existing = {}
    if os.path.isfile(po):
        old, fuzzy = parse_po(po)
        existing = {k: v["msgstr"] for k, v in old.items() if k not in fuzzy}
    gloss = load_glossary(glossary_path)
    tr, seeded, kept = {}, 0, 0
    for key, e in cat.entries.items():
        val = existing.get(key)
        has = bool(val) and (any(val) if isinstance(val, list) else True)
        if has:
            tr[key] = val
            kept += 1
        else:
            g = gloss.get(key) or gloss.get((None, key[1]))
            if e["plural"]:
                # plurals are seeded from a JSON list: ["form for 1", "form for other numbers"]
                if isinstance(g, list) and len(g) >= 2 and all(isinstance(x, str) and x for x in g[:2]):
                    tr[key] = g[:2]
                    seeded += 1
            elif isinstance(g, str) and g:
                tr[key] = g
                seeded += 1
    write_entries(po, cat, domain, lang=lang, translations=tr)
    print(f"po: {os.path.relpath(po, root)} ({len(cat.entries)} strings, {kept} kept, {seeded} seeded from glossary)")


def cmd_mo(root):
    lang_dir = os.path.join(root, "languages")
    if not os.path.isdir(lang_dir):
        print("mo: no languages/ directory")
        return
    for fn in sorted(os.listdir(lang_dir)):
        if fn.endswith(".po"):
            mo = os.path.join(lang_dir, fn[:-3] + ".mo")
            n = compile_mo(os.path.join(lang_dir, fn), mo)
            print(f"mo: {fn} -> {os.path.basename(mo)} ({n} translated)")


def cmd_status(root, kind, domain, lang):
    _d, pot, po, _m = paths_for(root, kind, domain, lang)
    if not os.path.isfile(po):
        print(f"status: {po} not found - run `po` first")
        return 1
    entries, fuzzy = parse_po(po)
    missing = []
    for key, e in entries.items():
        val = e["msgstr"]
        done = any(val) if isinstance(val, list) else bool(val)
        if not done or key in fuzzy:
            missing.append(key)
    print(f"status: {len(entries) - len(missing)}/{len(entries)} translated for {lang}")
    for ctx, msgid in missing:
        print("  UNTRANSLATED" + (f" [{ctx}]" if ctx else "") + f": {msgid!r}")
    return 1 if missing else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["pot", "po", "mo", "status", "all"])
    ap.add_argument("project_dir")
    ap.add_argument("--lang", action="append", help="locale, e.g. fa_IR (repeatable). Default: fa_IR")
    ap.add_argument("--domain", help="text domain (default: read from the plugin/theme header)")
    ap.add_argument("--glossary", help="JSON seed dictionary (default: ../assets/fa-glossary.json)")
    a = ap.parse_args()

    root = os.path.abspath(a.project_dir)
    kind = detect_project(root)
    if not kind:
        sys.exit("error: no plugin header or style.css theme header found in " + root)
    domain = a.domain or detect_domain(root, kind)
    if not domain:
        sys.exit("error: could not read 'Text Domain' header")
    langs = a.lang or ["fa_IR"]
    gloss = a.glossary or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fa-glossary.json")

    rc = 0
    if a.command in ("pot", "all"):
        cmd_pot(root, kind, domain)
    if a.command in ("po", "all"):
        for lang in langs:
            cmd_po(root, kind, domain, lang, gloss if lang.startswith("fa") else None)
    if a.command in ("mo", "all"):
        cmd_mo(root)
    if a.command in ("status", "all"):
        for lang in langs:
            rc |= cmd_status(root, kind, domain, lang)
    sys.exit(0 if a.command != "status" else rc)


if __name__ == "__main__":
    main()
