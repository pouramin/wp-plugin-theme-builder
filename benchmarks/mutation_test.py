#!/usr/bin/env python3
"""
mutation_test.py - measure what scripts/check_project.py actually catches.

Method: scaffold one clean plugin, then for every case below copy it, inject exactly ONE
known defect, run the checker and look for a NEW finding whose message matches what a correct
detection would say (`expect`). Cases whose defect a static regex pass cannot reasonably see are
still included on purpose: the table is the honest map of what the checker covers.

Usage:  python benchmarks/mutation_test.py [--json results/mutation.json] [--md results/mutation.md]
Needs only Python 3. Uses the skill in this repository (../scripts).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
SLUG = "mut-demo"
PY = sys.executable
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def run(*args):
    return subprocess.run([PY, *args], capture_output=True, text=True, encoding="utf-8", env=ENV)


def rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s)


def edit(d, rel, old, new, count=1):
    p = os.path.join(d, rel)
    s = rd(p)
    if old not in s:
        raise SystemExit(f"mutation anchor not found in {rel}: {old[:50]!r}")
    wr(p, s.replace(old, new, count))


def append_method(d, rel, code):
    """Insert a method just before the final closing brace of a class file."""
    p = os.path.join(d, rel)
    s = rd(p).rstrip()
    assert s.endswith("}")
    wr(p, s[:-1] + "\n" + code + "\n}\n")


# --------------------------------------------------------------------------------------------
# Each case: id, SKILL.md rule it violates, description, mutate(dir), regex a correct detection
# would match in a NEW finding line.
# --------------------------------------------------------------------------------------------
SH = "includes/class-shortcode.php"
SP = "includes/class-settings-page.php"
PL = "includes/class-plugin.php"


def m_no_abspath(d):
    edit(d, SH, "defined( 'ABSPATH' ) || exit;\n", "")


def m_wrong_domain(d):
    append_method(d, SH, "\tpublic function m1() { return __( 'Hi', 'some-other-plugin' ); }")


def m_variable_domain(d):
    append_method(d, SH, "\tpublic function m2( $d ) { return __( 'Hi there', $d ); }")


def m_echo_var(d):
    append_method(d, SH, "\tpublic function m3() { $x = get_option( 'a' ); echo $x; }")


def m_echo_call(d):
    append_method(d, SH, "\tpublic function m4() { echo get_option( 'mut_demo_a' ); }")


def m_printf_var(d):
    append_method(d, SH, "\tpublic function m5( $url ) { printf( '<a href=\"%s\">go</a>', $url ); }")


def m_get_unsanitised(d):
    append_method(d, SH, "\tpublic function m6() { $id = $_GET['id']; return $id; }")


def m_post_laundered(d):
    append_method(d, SH, "\tpublic function m7() { $data = wp_unslash( $_POST ); update_option( 'mut_demo_x', $data ); }")


def m_admin_post_no_auth(d):
    append_method(d, SH, (
        "\tpublic function m8() {\n"
        "\t\tadd_action( 'admin_post_mut_demo_save', array( $this, 'save' ) );\n\t}\n"
        "\tpublic function save() {\n"
        "\t\t$v = isset( $_POST['v'] ) ? sanitize_text_field( wp_unslash( $_POST['v'] ) ) : '';\n"
        "\t\tupdate_option( 'mut_demo_v', $v );\n"
        "\t\twp_safe_redirect( admin_url() );\n\t\texit;"))


def m_rest_no_perm(d):
    append_method(d, SH, (
        "\tpublic function m9() {\n"
        "\t\tadd_action( 'rest_api_init', function () {\n"
        "\t\t\tregister_rest_route( 'mut/v1', '/x', array( 'methods' => 'POST', 'callback' => '__return_true' ) );\n"
        "\t\t} );"))


def m_rest_open_write(d):
    append_method(d, SH, (
        "\tpublic function m10() {\n"
        "\t\tadd_action( 'rest_api_init', function () {\n"
        "\t\t\tregister_rest_route( 'mut/v1', '/x', array( 'methods' => 'POST', 'callback' => 'mut_write', 'permission_callback' => '__return_true' ) );\n"
        "\t\t} );"))


def m_sql_inline(d):
    append_method(d, SH, "\tpublic function m11( $id ) { global $wpdb; return $wpdb->get_results( \"SELECT * FROM {$wpdb->posts} WHERE ID = $id\" ); }")


def m_sql_multiline(d):
    append_method(d, SH, (
        "\tpublic function m12( $id ) {\n\t\tglobal $wpdb;\n"
        "\t\t$sql = \"SELECT * FROM {$wpdb->posts} WHERE ID = \" . $id;\n"
        "\t\treturn $wpdb->get_results( $sql );"))


def m_css_physical(d):
    p = os.path.join(d, "assets/css/frontend.css")
    wr(p, rd(p) + "\n.x { margin-left: 10px; float: left; text-align: right; }\n")


def m_css_translate(d):
    p = os.path.join(d, "assets/css/frontend.css")
    wr(p, rd(p) + "\n.y { transform: translateX(12px); background-position: left center; }\n")


def m_concat_i18n(d):
    append_method(d, SH, "\tpublic function m13( $n ) { return __( 'Hello ', 'mut-demo' ) . $n . __( ' you have mail', 'mut-demo' ); }")


def m_cdn(d):
    append_method(d, SH, "\tpublic function m14() { wp_enqueue_script( 'x', 'https://cdn.jsdelivr.net/npm/x/x.js' ); }")


def m_ajax_no_nonce(d):
    append_method(d, SH, (
        "\tpublic function m15() {\n"
        "\t\tadd_action( 'wp_ajax_nopriv_mut_x', array( $this, 'ajax' ) );\n\t}\n"
        "\tpublic function ajax() {\n\t\twp_send_json_success( 1 );"))


def m_uninstall_incomplete(d):
    edit(d, "uninstall.php", "delete_option( 'mut_demo_options' );", "// forgot to delete anything")


def m_unserialize(d):
    append_method(d, SH, "\tpublic function m16() { return unserialize( get_option( 'mut_demo_blob' ) ); }")


def m_raw_http(d):
    append_method(d, SH, "\tpublic function m17( $u ) { return file_get_contents( $u ); }")


def m_include_user(d):
    append_method(d, SH, "\tpublic function m18() { include WP_CONTENT_DIR . '/' . sanitize_text_field( $_GET['p'] ); }")


def m_eval(d):
    append_method(d, SH, "\tpublic function m19( $c ) { eval( $c ); }")


def m_header_domain(d):
    edit(d, f"{SLUG}.php", "Text Domain:       mut-demo", "Text Domain:       something-else")


def m_header_requires_php(d):
    edit(d, f"{SLUG}.php", " * Requires PHP:      7.4\n", "")


def m_php8_syntax(d):
    append_method(d, SH, "\tpublic function m20( $x ) { return match ( $x ) { 1 => 'a', default => 'b' }; }")


def m_po_placeholder(d):
    p = os.path.join(d, "languages/mut-demo-fa_IR.po")
    s = rd(p)
    s = re.sub(r'(msgid "Hello, world!"\nmsgstr )"[^"]*"', r'\1"سلام %s"', s)
    wr(p, s)


def m_po_arabic_yeh(d):
    p = os.path.join(d, "languages/mut-demo-fa_IR.po")
    wr(p, rd(p).replace("سلام دنیا!", "سلام دنيا!"))


def m_po_untranslated(d):
    p = os.path.join(d, "languages/mut-demo-fa_IR.po")
    wr(p, re.sub(r'(msgid "Save Changes"\nmsgstr )"[^"]*"', r'\1""', rd(p)))


def m_letter_spacing(d):
    p = os.path.join(d, "assets/css/frontend.css")
    wr(p, rd(p) + "\n.z { letter-spacing: 0.08em; }\n")


def m_debug_leftover(d):
    append_method(d, SH, "\tpublic function m21( $v ) { var_dump( $v ); error_log( print_r( $v, true ) ); }")


CASES = [
    # id, rule (SKILL.md Step 4 #), description, mutate, expect-regex
    ("M01", "2", "PHP file with class but no ABSPATH guard", m_no_abspath, r"ABSPATH"),
    ("M02", "7", "i18n call uses a foreign text domain", m_wrong_domain, r"uses domain"),
    ("M03", "7", "i18n call uses a variable text domain", m_variable_domain, r"string literal"),
    ("M04", "3", "echo $variable without escaping", m_echo_var, r"without late escaping"),
    ("M05", "3", "echo of a function result without escaping", m_echo_call, r"escap"),
    ("M06", "3", "printf() of a variable into HTML without escaping", m_printf_var, r"escap"),
    ("M07", "3", "$_GET read without sanitising", m_get_unsanitised, r"superglobal"),
    ("M08", "3", "$_POST only wp_unslash()ed then stored (not sanitised)", m_post_laundered, r"superglobal|sanitis"),
    ("M09", "4", "admin_post handler: no nonce, no capability check", m_admin_post_no_auth, r"nonce|capabilit|current_user_can"),
    ("M10", "4", "register_rest_route without permission_callback", m_rest_no_perm, r"permission_callback"),
    ("M11", "4", "write route made public with __return_true", m_rest_open_write, r"__return_true|public|permission"),
    ("M12", "5", "SQL with interpolated variable inside get_results()", m_sql_inline, r"prepare"),
    ("M13", "5", "SQL built on a previous line, then passed to get_results()", m_sql_multiline, r"prepare"),
    ("M14", "8", "physical margin-left / float / text-align in CSS", m_css_physical, r"physical"),
    ("M15", "8", "translateX / background-position: left (not fixed by logical props)", m_css_translate, r"translateX|background-position|direction|rtl"),
    ("M16", "8", "letter-spacing on Persian-capable text", m_letter_spacing, r"letter-spacing"),
    ("M17", "7", "sentence built by concatenating __() calls", m_concat_i18n, r"concat"),
    ("M18", "6", "script loaded from a CDN", m_cdn, r"CDN"),
    ("M19", "4", "wp_ajax_nopriv_ handler without nonce", m_ajax_no_nonce, r"nonce"),
    ("M20", "9", "uninstall.php does not remove the plugin's option", m_uninstall_incomplete, r"uninstall|option"),
    ("M21", "5", "unserialize() on stored data", m_unserialize, r"unserialize"),
    ("M22", "5", "file_get_contents() on a URL instead of wp_remote_get()", m_raw_http, r"wp_remote|file_get_contents|remote"),
    ("M23", "3", "include of a user-controlled path", m_include_user, r"include|traversal|LFI"),
    ("M24", "-", "eval() call", m_eval, r"eval"),
    ("M25", "-", "plugin header Text Domain differs from folder slug", m_header_domain, r"Text Domain"),
    ("M26", "-", "plugin header missing 'Requires PHP'", m_header_requires_php, r"Requires PHP"),
    ("M27", "-", "PHP 8-only syntax (match) in a plugin declaring PHP 7.4", m_php8_syntax, r"match|PHP 8|7\.4|syntax"),
    ("M28", "-", "Persian .po loses a %s placeholder", m_po_placeholder, r"placeholder"),
    ("M29", "-", "Persian .po uses Arabic yeh (ي) instead of Persian yeh (ی)", m_po_arabic_yeh, r"Arabic"),
    ("M30", "-", "Persian .po leaves a string untranslated", m_po_untranslated, r"untranslated"),
    ("M31", "-", "leftover var_dump()/error_log() debug code", m_debug_leftover, r"var_dump|error_log|debug"),
]

def grader_fails(d):
    out = os.path.join(os.path.dirname(d), "grade.json")
    run(os.path.join(ROOT, "benchmarks", "grade.py"), d, "--kind", "plugin", "--json", out)
    try:
        with open(out, encoding="utf-8") as fh:
            return {k for k, v in json.load(fh)["checks"].items() if v["status"] == "fail"}
    except (OSError, ValueError):
        return set()


LINE = re.compile(r"^\[(ERROR|WARN |INFO )\]\s+(.*)$")


def findings(out):
    res = set()
    for ln in out.splitlines():
        m = LINE.match(ln)
        if m:
            res.add((m.group(1).strip(), re.sub(r":\d+:", ":", m.group(2), count=1)))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--md")
    a = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="wpmut_")
    try:
        clean = os.path.join(tmp, SLUG)
        r = run(os.path.join(SCRIPTS, "scaffold.py"), "plugin", "--name", "Mut Demo", "--slug", SLUG, "--out", tmp,
                "--name-fa", "نمونه", "--description-fa", "نمونه آزمایشی")
        if r.returncode:
            sys.exit(r.stderr or r.stdout)
        base = run(os.path.join(SCRIPTS, "check_project.py"), clean)
        base_f = findings(base.stdout)
        print(f"clean scaffold: exit={base.returncode}, findings={sorted(base_f)}")
        base_g = grader_fails(clean)

        rows = []
        for cid, rule, desc, fn, expect in CASES:
            d = os.path.join(tmp, "case_" + cid, SLUG)
            shutil.copytree(clean, d)
            fn(d)
            res = run(os.path.join(SCRIPTS, "check_project.py"), d)
            new = sorted(findings(res.stdout) - base_f)
            hit = [f for f in new if re.search(expect, f[1], re.I)]
            crashed = "Traceback" in res.stderr
            g_new = sorted(grader_fails(d) - base_g)
            rows.append({"id": cid, "rule": rule, "defect": desc, "caught": bool(hit) and not crashed,
                         "crashed": crashed, "grader_caught": bool(g_new), "grader_new_fails": g_new, "matching": [f"{l}: {m}" for l, m in hit][:2],
                         "other_new_findings": [f"{l}: {m}" for l, m in new if (l, m) not in hit][:3]})
            print(f"{cid} checker:{'CAUGHT' if rows[-1]['caught'] else 'missed':6} grader:{'CAUGHT' if g_new else 'missed':6} {'CRASH ' if crashed else ''}{desc}")

        caught = sum(r["caught"] for r in rows)
        gc = sum(r["grader_caught"] for r in rows)
        either = sum(r["caught"] or r["grader_caught"] for r in rows)
        print(f"\nskill checker caught {caught}/{len(rows)}; independent grader caught {gc}/{len(rows)}; either {either}/{len(rows)}")
        if a.json:
            os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
            with open(a.json, "w", encoding="utf-8") as fh:
                json.dump({"caught": caught, "grader_caught": gc, "either": either, "total": len(rows), "rows": rows}, fh, ensure_ascii=False, indent=2)
        if a.md:
            os.makedirs(os.path.dirname(os.path.abspath(a.md)), exist_ok=True)
            with open(a.md, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(f"# Checker mutation test\n\nOne defect injected at a time into a clean scaffold. The skill's own checker "
                         f"(`scripts/check_project.py`) caught **{caught} of {len(rows)}**; the independent grader "
                         f"(`benchmarks/grade.py`) caught **{gc} of {len(rows)}**; together **{either} of {len(rows)}**.\n\n")
                fh.write("| ID | SKILL.md rule | Injected defect | Skill checker | Independent grader | What the skill checker said (new findings) |\n|---|---|---|---|---|---|\n")
                for r in rows:
                    said = "; ".join(r["matching"]) or ("; ".join(r["other_new_findings"]) or "nothing new")
                    fh.write(f"| {r['id']} | {r['rule']} | {r['defect']} | {'caught' if r['caught'] else '**missed**'} | "
                             f"{'caught' if r['grader_caught'] else '**missed**'} | {said.replace('|', '/')} |\n")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
