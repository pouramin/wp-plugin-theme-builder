#!/usr/bin/env python3
"""
build_release.py - build the zip you upload to claude.ai (Settings > Skills) or unpack into a skills folder.

It contains ONLY what the skill needs at run time: SKILL.md, references/, scripts/, assets/. Examples,
benchmarks, tests and docs stay in the repository. The folder name inside the zip is the skill name
(`wp-plugin-theme-builder`), which must equal the `name:` field in SKILL.md.

Usage:  python tools/build_release.py [--out dist]
"""
import argparse
import os
import re
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
INCLUDE = ["SKILL.md", "LICENSE", "references", "scripts", "assets"]
SKIP_DIRS = {"__pycache__", ".git", "node_modules"}
SKIP_EXT = (".pyc", ".pyo", ".zip", ".log")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    a = ap.parse_args()

    skill = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
    name = re.search(r"^name:\s*(\S+)", skill, re.M).group(1)
    version = "0.0.0"
    log = os.path.join(ROOT, "CHANGELOG.md")
    if os.path.isfile(log):
        m = re.search(r"^##\s*\[?v?(\d+\.\d+\.\d+)", open(log, encoding="utf-8").read(), re.M)
        version = m.group(1) if m else version

    os.makedirs(a.out, exist_ok=True)
    out = os.path.join(a.out, f"{name}-skill-{version}.zip")
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for item in INCLUDE:
            p = os.path.join(ROOT, item)
            if os.path.isfile(p):
                z.write(p, f"{name}/{item}")
                n += 1
                continue
            for dp, dn, fn in os.walk(p):
                dn[:] = sorted(d for d in dn if d not in SKIP_DIRS)
                for f in sorted(fn):
                    if f.endswith(SKIP_EXT):
                        continue
                    full = os.path.join(dp, f)
                    z.write(full, f"{name}/" + os.path.relpath(full, ROOT).replace(os.sep, "/"))
                    n += 1
    print(f"{n} files -> {out}")


if __name__ == "__main__":
    main()
