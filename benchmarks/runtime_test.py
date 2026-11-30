#!/usr/bin/env python3
"""
runtime_test.py - run a plugin inside a REAL WordPress (WordPress Playground, PHP compiled to WASM)
with WP_DEBUG on, and exercise it with benchmarks/runtime/probe_plugin_A.php.

Usage:
    python benchmarks/runtime_test.py <plugin_dir> --cli <path/to/@wp-playground/cli/cli.js> \
           --out benchmarks/results/runtime_A_after.json [--php 7.4] [--wp latest]

Install the CLI once (outside this repo is fine):  npm i @wp-playground/cli
First run downloads WordPress (~25 MB); each run takes about a minute.

Phases (one WordPress boot): en -> content, shortcode, Jalali, REST, admin, security;
fa -> site language fa_IR, runtime translation coverage; end -> deactivate + uninstall.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROBES = {"plugin": os.path.join(HERE, "runtime", "probe_plugin_A.php"), "theme": os.path.join(HERE, "runtime", "probe_theme_B.php"),
          "classic": os.path.join(HERE, "runtime", "probe_theme_classic.php")}

FUNCS_1 = ["__", "_e", "esc_html__", "esc_attr__", "esc_html_e", "esc_attr_e"]
FUNCS_2 = ["_x", "_ex", "esc_html_x", "esc_attr_x"]


def unq(s):
    return s.replace("\\'", "'").replace("\\\\", "\\")


def extract_strings(root, slug):
    """Independent of the skill's tooling: plain regexes over single-quoted literals."""
    q = r"'((?:[^'\\]|\\.)*)'"
    d = re.escape(slug)
    out, seen = [], set()
    for dp, dn, fn in os.walk(root):
        dn[:] = [x for x in dn if x not in ("languages", "node_modules", "dist")]
        for f in fn:
            if not f.endswith(".php"):
                continue
            src = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
            for name in FUNCS_1:
                for m in re.finditer(r"(?<![\w$>:])" + name + r"\(\s*" + q + r"\s*,\s*'" + d + r"'\s*\)", src):
                    k = (None, unq(m.group(1)))
                    if k not in seen:
                        seen.add(k)
                        out.append(list(k))
            for name in FUNCS_2:
                for m in re.finditer(r"(?<![\w$>:])" + name + r"\(\s*" + q + r"\s*,\s*" + q + r"\s*,\s*'" + d + r"'\s*\)", src):
                    k = (unq(m.group(2)), unq(m.group(1)))
                    if k not in seen:
                        seen.add(k)
                        out.append([k[0], k[1]])
    # msgid first, ctx second in the probe's expectation: normalise to [ctx, msgid]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plugin_dir", help="folder of the plugin or theme (folder name = slug)")
    ap.add_argument("--kind", choices=["plugin", "theme", "classic"], default="plugin",
                    help="plugin; theme = block theme; classic = PHP-template theme or a child of one")
    ap.add_argument("--parent-dir", help="classic: folder of the parent theme when testing a child theme (mounted beside it)")
    ap.add_argument("--with-plugin", action="append", default=[], metavar="SLUG",
                    help="install and activate this wordpress.org plugin first (for example: elementor); repeatable")
    ap.add_argument("--cli", required=True, help="path to @wp-playground/cli/cli.js")
    ap.add_argument("--out", required=True)
    ap.add_argument("--php", default="7.4")
    ap.add_argument("--wp", default="latest")
    ap.add_argument("--show-errors", action="store_true", help="WP_DEBUG_DISPLAY on: print PHP errors in the output (debugging a crash)")
    a = ap.parse_args()

    plugin_dir = os.path.abspath(a.plugin_dir)
    slug = os.path.basename(plugin_dir)
    if a.kind == "plugin":
        main_file = next(f for f in sorted(os.listdir(plugin_dir)) if f.endswith(".php") and "Plugin Name:" in open(os.path.join(plugin_dir, f), encoding="utf-8", errors="replace").read(4096))
        plugin_file = f"{slug}/{main_file}"
    else:
        plugin_file = slug

    work = tempfile.mkdtemp(prefix="wprt_")
    res_dir = os.path.join(work, "results")
    os.makedirs(res_dir)
    shutil.copy(PROBES[a.kind], os.path.join(res_dir, "probe.php"))
    strings = extract_strings(plugin_dir, slug)
    parent_slug = os.path.basename(os.path.abspath(a.parent_dir)) if a.parent_dir else None
    json.dump({"slug": slug, "plugin_file": plugin_file, "strings": strings, "parent": parent_slug,
               "elementor": "elementor" in a.with_plugin}, open(os.path.join(res_dir, "config.json"), "w", encoding="utf-8"), ensure_ascii=False)

    def run_step(phase):
        return {"step": "runPHP", "code": f"<?php $PHASE = '{phase}'; require '/results/probe.php';"}

    steps = [
        {"step": "defineWpConfigConsts", "consts": {"WP_DEBUG": True, "WP_DEBUG_LOG": True, "WP_DEBUG_DISPLAY": a.show_errors, "SCRIPT_DEBUG": True}},
    ]
    for pl in a.with_plugin:
        steps.append({"step": "installPlugin", "pluginData": {"resource": "wordpress.org/plugins", "slug": pl}, "options": {"activate": True}})
    steps += [
        ({"step": "activatePlugin", "pluginPath": plugin_file} if a.kind == "plugin"
         else {"step": "activateTheme", "themeFolderName": slug}),
    ]
    if a.kind == "classic":
        # one WordPress request per template view (header.php is loaded with require_once)
        views = ["setup", "home", "single", "page", "category", "search", "search0", "notfound", "xss"]
        if "elementor" in a.with_plugin and not a.parent_dir:
            views.append("canvas")
        steps += [run_step(v) for v in views]
    else:
        steps.append(run_step("en"))
    steps += [
        # Force the site locale for every later request (the WPLANG option alone is not honoured in Playground).
        {"step": "writeFile", "path": "/wordpress/wp-content/mu-plugins/force-fa.php",
         "data": "<?php add_filter( 'pre_determine_locale', function () { return 'fa_IR'; } ); add_filter( 'locale', function () { return 'fa_IR'; } );"},
        run_step("fa"),
    ]
    if a.kind == "plugin":
        steps.append(run_step("end"))
    bp = {"landingPage": "/", "preferredVersions": {"php": a.php, "wp": a.wp}, "steps": steps}
    bp_path = os.path.join(work, "blueprint.json")
    json.dump(bp, open(bp_path, "w", encoding="utf-8"))

    cmd = ["node", a.cli, "run-blueprint", "--blueprint", bp_path, "--php", a.php,
           "--mount-dir", plugin_dir, f"/wordpress/wp-content/{'plugins' if a.kind == 'plugin' else 'themes'}/{slug}",
           "--mount-dir", res_dir, "/results"]
    if a.parent_dir:
        cmd += ["--mount-dir", os.path.abspath(a.parent_dir), f"/wordpress/wp-content/themes/{parent_slug}"]
    print("running WordPress ... (about a minute)")
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    tail = "\n".join((p.stdout + p.stderr).strip().splitlines()[-60:])

    phases = {}
    for f in sorted(os.listdir(res_dir)):  # phase_<name>.json, one per probe phase
        m = re.fullmatch(r"phase_(\w+)\.json", f)
        if m:
            phases[m.group(1)] = json.load(open(os.path.join(res_dir, f), encoding="utf-8"))
    checks = {}
    for ph, d in phases.items():
        for k, v in d.get("checks", {}).items():
            checks[k] = v
    ran = bool(phases)
    summary = {
        "plugin": slug, "ran_in_wordpress": ran, "exit_code": p.returncode,
        "php": next((d["php"] for d in phases.values()), None), "wp": next((d["wp"] for d in phases.values()), None),
        "passed": sum(1 for v in checks.values() if v["pass"]), "total": len(checks),
        "i18n": phases.get("fa", {}).get("i18n"), "is_rtl_in_fa": phases.get("fa", {}).get("is_rtl"),
        "debug_log_plugin_lines": phases.get("end", phases.get("fa", phases.get("en", {}))).get("debug_log_plugin_lines", []),
        "debug_log_total_lines": phases.get("end", phases.get("fa", phases.get("en", {}))).get("debug_log_total_lines"),
        "debug_log_other_lines": phases.get("end", phases.get("fa", phases.get("en", {}))).get("debug_log_other_lines", []),
        "checks": checks, "cli_tail": tail if not ran else "",
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(summary, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"WordPress {summary['wp']} / PHP {summary['php']}: {summary['passed']}/{summary['total']} runtime checks passed")
    for k, v in checks.items():
        if not v["pass"]:
            print(f"  FAIL {k}: {v['detail']}")
    if summary["i18n"]:
        print(f"  runtime translation: {summary['i18n']['translated']}/{summary['i18n']['total']}")
    if not ran:
        print("  WordPress did not run:\n" + tail)
    shutil.rmtree(work, ignore_errors=True)
    sys.exit(0 if ran else 3)


if __name__ == "__main__":
    main()
