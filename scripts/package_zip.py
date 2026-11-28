#!/usr/bin/env python3
"""
package_zip.py - build an installable WordPress zip (folder name = slug at the zip root).

Usage:  python3 package_zip.py <project_dir> [--out DIR] [--skip-check]

Runs check_project.py first (unless --skip-check) and refuses to package when it reports
errors. Excludes dev-only files. Uses forward slashes so the zip installs on any OS.
"""
import argparse
import os
import re
import subprocess
import sys
import zipfile

EXCLUDE_DIRS = {".git", ".github", "node_modules", "tests", ".idea", ".vscode", "__pycache__"}
EXCLUDE_FILES = {".DS_Store", "Thumbs.db", ".gitignore", ".editorconfig", "composer.lock", "package-lock.json", "phpcs.xml", "phpunit.xml"}
EXCLUDE_EXT = (".zip", ".log", ".map", ".orig", ".swp")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--out", default=".")
    ap.add_argument("--skip-check", action="store_true")
    a = ap.parse_args()

    root = os.path.abspath(a.project_dir)
    slug = os.path.basename(root)
    here = os.path.dirname(os.path.abspath(__file__))
    if not a.skip_check:
        rc = subprocess.run([sys.executable, os.path.join(here, "check_project.py"), root]).returncode
        if rc != 0:
            sys.exit("refusing to package: fix the errors above (or pass --skip-check)")

    version = "0.0.0"
    for f in ("style.css", slug + ".php"):
        p = os.path.join(root, f)
        if os.path.isfile(p):
            m = re.search(r"^[ \t/*#@]*Version:\s*([\w.\-]+)", open(p, encoding="utf-8", errors="replace").read(8192), re.M)
            if m:
                version = m.group(1)
                break

    os.makedirs(a.out, exist_ok=True)
    out = os.path.abspath(os.path.join(a.out, f"{slug}-{version}.zip"))
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
            for fn in sorted(filenames):
                if fn in EXCLUDE_FILES or fn.endswith(EXCLUDE_EXT):
                    continue
                full = os.path.join(dirpath, fn)
                arc = slug + "/" + os.path.relpath(full, root).replace(os.sep, "/")
                z.write(full, arc)
                count += 1
    print(f"packaged {count} files -> {out}")


if __name__ == "__main__":
    main()
