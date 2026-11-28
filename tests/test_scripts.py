"""
Self-tests for the skill's scripts. Standard library only.

    python -m unittest discover -s tests -v

They cover the happy path of the scaffold -> i18n -> check -> package workflow and pin every bug that
benchmark runs found (see CHANGELOG.md), so those fixes cannot silently regress.
"""
import gettext
import io
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], capture_output=True,
                          text=True, encoding="utf-8", env=ENV)


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


class Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wptb_")
        self.addCleanup(shutil.rmtree, self.tmp, True)


class ScaffoldWorkflow(Tmp):
    def scaffold(self, kind, slug, *extra):
        r = run("scaffold.py", kind, "--name", slug.title().replace("-", " "), "--slug", slug, "--out", self.tmp,
                "--name-fa", "نام", "--description-fa", "توضیح", *extra)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return os.path.join(self.tmp, slug)

    def test_plugin_is_clean_and_translated(self):
        d = self.scaffold("plugin", "demo-plugin")
        for f in ("demo-plugin.php", "uninstall.php", "readme.txt", "languages/demo-plugin.pot",
                  "languages/demo-plugin-fa_IR.po", "languages/demo-plugin-fa_IR.mo"):
            self.assertTrue(os.path.isfile(os.path.join(d, f)), f)
        r = run("check_project.py", d)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 error(s)", r.stdout)

    def test_block_theme_is_clean(self):
        d = self.scaffold("block-theme", "demo-theme", "--no-font")
        r = run("check_project.py", d)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_elementor_addon_is_clean(self):
        d = self.scaffold("elementor-addon", "demo-addon")
        self.assertIn("Requires Plugins:  elementor", read(os.path.join(d, "demo-addon.php")))
        r = run("check_project.py", d)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_package_has_slug_at_zip_root(self):
        import zipfile
        d = self.scaffold("plugin", "zip-demo")
        out = os.path.join(self.tmp, "dist")
        r = run("package_zip.py", d, "--out", out)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        names = zipfile.ZipFile(os.path.join(out, "zip-demo-0.1.0.zip")).namelist()
        self.assertEqual({n.split("/")[0] for n in names}, {"zip-demo"})
        self.assertIn("zip-demo/languages/zip-demo-fa_IR.mo", names)

    def test_package_refuses_when_checker_fails(self):
        d = self.scaffold("plugin", "bad-demo")
        with open(os.path.join(d, "includes", "class-shortcode.php"), "a", encoding="utf-8") as fh:
            fh.write("\neval( $x );\n")
        r = run("package_zip.py", d, "--out", os.path.join(self.tmp, "dist"))
        self.assertNotEqual(r.returncode, 0)


class I18n(Tmp):
    PO = ('msgid ""\nmsgstr ""\n"Content-Type: text/plain; charset=UTF-8\\n"\n"Plural-Forms: nplurals=2; plural=(n > 1);\\n"\n\n'
          'msgid "%s item"\nmsgid_plural "%s items"\nmsgstr[0] "%s مورد"\nmsgstr[1] "%s مورد"\n\n'
          'msgctxt "noun"\nmsgid "Post"\nmsgstr "نوشته"\n\n'
          'msgid "He said \\"hi\\""\nmsgstr "گفت «سلام»"\n')

    def compile(self, newline):
        import i18n_tool as t
        po, mo = os.path.join(self.tmp, "x.po"), os.path.join(self.tmp, "x.mo")
        with open(po, "w", encoding="utf-8", newline=newline) as fh:
            fh.write(self.PO)
        t.compile_mo(po, mo)
        with open(mo, "rb") as fh:
            return gettext.GNUTranslations(fh)

    def test_plural_context_and_escaped_quotes_round_trip(self):
        for nl in ("\n", "\r\n"):  # Poedit on Windows writes CRLF
            tr = self.compile(nl)
            self.assertEqual(tr.ngettext("%s item", "%s items", 5), "%s مورد")
            self.assertEqual(tr.pgettext("noun", "Post"), "نوشته")
            self.assertEqual(tr.gettext('He said "hi"'), "گفت «سلام»")

    def test_po_merge_keeps_existing_translations(self):
        d = os.path.join(self.tmp, "keep-demo")
        r = run("scaffold.py", "plugin", "--name", "Keep Demo", "--slug", "keep-demo", "--out", self.tmp)
        self.assertEqual(r.returncode, 0)
        po = os.path.join(d, "languages", "keep-demo-fa_IR.po")
        text = read(po).replace('msgstr "سلام دنیا!"', 'msgstr "سلام، دنیا!"')
        with open(po, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        run("i18n_tool.py", "all", d, "--lang", "fa_IR")
        self.assertIn("سلام، دنیا!", read(po))


class Regressions(Tmp):
    def test_symmetric_css_shorthand_is_not_flagged(self):
        """A 3-value `margin: 0 0 .5rem` has equal left/right, so it is RTL-safe (was a false positive)."""
        d = os.path.join(self.tmp, "css-demo")
        run("scaffold.py", "plugin", "--name", "Css Demo", "--slug", "css-demo", "--out", self.tmp,
            "--name-fa", "ن", "--description-fa", "ت")
        css = os.path.join(d, "assets", "css", "frontend.css")
        with open(css, "a", encoding="utf-8") as fh:
            fh.write(".a{margin:0 0 .5rem;padding:1px 2px 3px;margin:1px 2px;}\n")
        self.assertNotIn("physical", run("check_project.py", d).stdout)
        with open(css, "a", encoding="utf-8") as fh:
            fh.write(".b{margin:1px 2px 3px 4px;}\n.c{float:left;}\n")
        self.assertIn("physical", run("check_project.py", d).stdout)

    def test_font_fetch_uses_resolved_npm_path_and_tarfile(self):
        """Windows: `npm` is npm.cmd (bare-name subprocess raised WinError 2); and `tar` globbed `[wght]`."""
        import scaffold
        member = "package/fonts/webfonts/Vazirmatn[wght].woff2"
        calls = []

        def fake_run(cmd, cwd=None, **kw):
            calls.append(cmd[0])
            with tarfile.open(os.path.join(cwd, "vazirmatn-9.9.9.tgz"), "w:gz") as tf:
                for name, data in ((member, b"WOFF2DATA"), ("package/OFL.txt", b"OFL")):
                    ti = tarfile.TarInfo(name)
                    ti.size = len(data)
                    tf.addfile(ti, io.BytesIO(data))
            return subprocess.CompletedProcess(cmd, 0)

        dest = os.path.join(self.tmp, "fonts")
        with mock.patch.object(scaffold.shutil, "which", return_value=r"C:\nodejs\npm.CMD"), \
                mock.patch.object(scaffold.subprocess, "run", side_effect=fake_run):
            ok, msg = scaffold.fetch_vazirmatn(dest)
        self.assertTrue(ok, msg)
        self.assertEqual(calls, [r"C:\nodejs\npm.CMD"])  # the resolved path, never the bare word "npm"
        self.assertEqual(read(os.path.join(dest, "OFL.txt")), "OFL")
        self.assertTrue(os.path.isfile(os.path.join(dest, "Vazirmatn-VF.woff2")))

    def test_jalali_recipe_normalises_offset_timezones(self):
        """IntlDateFormatter throws on '+00:00' (the WordPress default timezone); the doc recipe must handle it."""
        doc = read(os.path.join(ROOT, "references", "i18n-persian-rtl.md"))
        self.assertIn("myp_icu_timezone", doc)
        self.assertIn("'GMT' . $tz", doc)
        self.assertIn("catch ( \\Throwable", doc)


if __name__ == "__main__":
    unittest.main()
