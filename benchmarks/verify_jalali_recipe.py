#!/usr/bin/env python3
"""
verify_jalali_recipe.py - run the Jalali snippet from references/i18n-persian-rtl.md EXACTLY AS WRITTEN
inside real WordPress and assert its output for three site timezones.

Why: that doc once called an untested snippet "verified" and it fataled on a default site. This script is
the check that makes the note true. It extracts the first ```php block that defines myp_jalali_date().

Usage: python benchmarks/verify_jalali_recipe.py --cli <path/to/@wp-playground/cli/cli.js> [--out results/jalali_recipe.json]
Expect: "1 فروردین 1405" for 2026-03-21 (1 Farvardin 1405) at +00:00, +03:30 and Asia/Tehran.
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
DOC = os.path.join(ROOT, "references", "i18n-persian-rtl.md")
EXPECT = "1 فروردین 1405"
CASES = [("+00:00", "", 0), ("+03:30", "", 3.5), ("Asia/Tehran", "Asia/Tehran", 0)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cli", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "benchmarks", "results", "jalali_recipe.json"))
    ap.add_argument("--php", default="7.4")
    a = ap.parse_args()

    doc = open(DOC, encoding="utf-8").read()
    snippet = next(b for b in re.findall(r"```php\n(.*?)```", doc, re.S) if "function myp_jalali_date" in b)

    work = tempfile.mkdtemp(prefix="wpjal_")
    res = os.path.join(work, "results")
    os.makedirs(res)
    with open(os.path.join(res, "recipe.php"), "w", encoding="utf-8") as fh:
        fh.write("<?php\n" + snippet)
    cases = json.dumps([{"label": l, "tz": tz, "off": off} for l, tz, off in CASES])
    code = f"""<?php
require '/wordpress/wp-load.php';
require '/results/recipe.php';
$out = array( 'php' => PHP_VERSION, 'wp' => get_bloginfo( 'version' ), 'intl' => class_exists( 'IntlDateFormatter' ), 'rows' => array() );
$ts = gmmktime( 12, 0, 0, 3, 21, 2026 );
foreach ( json_decode( '{cases}', true ) as $c ) {{
	update_option( 'timezone_string', $c['tz'] );
	update_option( 'gmt_offset', $c['off'] );
	try {{
		$latin = myp_jalali_date( $ts, 'd MMMM y', true );
		$fa    = myp_jalali_date( $ts, 'd MMMM y', false );
	}} catch ( Throwable $e ) {{
		$latin = $fa = 'EXCEPTION ' . $e->getMessage();
	}}
	$out['rows'][] = array( 'site_timezone' => wp_timezone_string(), 'latin_digits_arg_true' => $latin, 'default_digits' => $fa );
}}
file_put_contents( '/results/out.json', wp_json_encode( $out, JSON_UNESCAPED_UNICODE ) );
echo 'ok';
"""
    bp = {"preferredVersions": {"php": a.php, "wp": "latest"},
          "steps": [{"step": "defineWpConfigConsts", "consts": {"WP_DEBUG": True, "WP_DEBUG_DISPLAY": False}},
                    {"step": "runPHP", "code": code}]}
    bp_path = os.path.join(work, "bp.json")
    json.dump(bp, open(bp_path, "w", encoding="utf-8"))
    p = subprocess.run(["node", a.cli, "run-blueprint", "--blueprint", bp_path, "--php", a.php,
                        "--mount-dir", res, "/results"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    f = os.path.join(res, "out.json")
    if not os.path.isfile(f):
        sys.exit("WordPress did not run:\n" + "\n".join((p.stdout + p.stderr).splitlines()[-30:]))
    out = json.load(open(f, encoding="utf-8"))
    ok = out["intl"] and all(r["latin_digits_arg_true"] == EXPECT for r in out["rows"])
    out["expected_with_latin_digits"] = EXPECT
    out["all_match"] = ok
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"WordPress {out['wp']} / PHP {out['php']} / intl={out['intl']}")
    for r in out["rows"]:
        print(f"  site timezone {r['site_timezone']:12} -> {r['latin_digits_arg_true']!r}   (default digits: {r['default_digits']!r})")
    print("RECIPE VERIFIED" if ok else "RECIPE FAILED")
    shutil.rmtree(work, ignore_errors=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
