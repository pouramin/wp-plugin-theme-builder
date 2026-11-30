"""
Tests for the classic-theme / child-theme scaffolds, `--digits fa`, the classic-template text check and
plural seeding from the glossary.

    python -m unittest discover -s tests -v
"""
import io
import json
import os
import re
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


def rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


class Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wptb_th_")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def scaffold(self, kind, slug, *extra):
        r = run("scaffold.py", kind, "--name", slug.title().replace("-", " "), "--slug", slug, "--out", self.tmp,
                "--name-fa", "نام", "--description-fa", "توضیح", *extra)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return os.path.join(self.tmp, slug)


class ClassicTheme(Tmp):
    def test_scaffold_is_complete_translated_and_clean(self):
        d = self.scaffold("classic-theme", "demo-classic", "--no-font")
        for f in ("style.css", "functions.php", "header.php", "footer.php", "index.php", "single.php", "page.php", "archive.php",
                  "search.php", "404.php", "comments.php", "sidebar.php", "inc/elementor.php", "template-parts/content.php",
                  "template-parts/content-none.php", "languages/fa_IR.po", "languages/fa_IR.mo", "languages/demo-classic.pot"):
            self.assertTrue(os.path.isfile(os.path.join(d, f)), f)
        r = run("check_project.py", d)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 error(s), 0 warning(s)", r.stdout)

    def test_elementor_locations_have_fallbacks(self):
        d = self.scaffold("classic-theme", "demo-classic", "--no-font")
        el = rd(os.path.join(d, "inc", "elementor.php"))
        self.assertIn("elementor/theme/register_locations", el)
        self.assertIn("register_all_core_location", el)
        self.assertIn("function_exists( 'elementor_theme_do_location' )", el)  # no-op without Elementor Pro
        for tpl, loc in (("header.php", "header"), ("footer.php", "footer"), ("single.php", "single"), ("archive.php", "archive"), ("404.php", "single")):
            text = rd(os.path.join(d, tpl))
            self.assertIn(f"_do_location( '{loc}' )", text, tpl)
            self.assertIn("<?php endif; ?>", text, tpl)  # the theme's own markup is the fallback

    def test_stylesheet_is_enqueued_from_the_template_directory(self):
        """With a child theme active, get_stylesheet_uri() is the CHILD's file: the parent must not use it."""
        for kind in ("classic-theme", "block-theme"):
            d = self.scaffold(kind, f"enq-{kind[:5]}", "--no-font")
            fn = rd(os.path.join(d, "functions.php"))
            call = re.search(r"wp_enqueue_style\(.*?;", fn, re.S).group(0)  # the statement, not the comments around it
            self.assertIn("get_template_directory_uri() . '/style.css'", call, kind)
            self.assertNotIn("get_stylesheet_uri", call, kind)

    def test_logical_css_only_and_a11y_basics(self):
        d = self.scaffold("classic-theme", "demo-classic", "--no-font")
        css = rd(os.path.join(d, "style.css"))
        for physical in ("margin-left", "margin-right", "padding-left", "padding-right", "text-align: left", "float: left", "float: right", "letter-spacing:"):
            self.assertNotIn(physical, css)
        self.assertIn(".screen-reader-text", css)
        self.assertIn("wp_body_open()", rd(os.path.join(d, "header.php")))
        self.assertIn("skip-link", rd(os.path.join(d, "header.php")))
        self.assertIn("rtl-language-support", css)

    def test_hardcoded_text_in_a_template_is_flagged_then_fixed(self):
        d = self.scaffold("classic-theme", "demo-classic", "--no-font")
        p404 = os.path.join(d, "404.php")
        with open(p404, "a", encoding="utf-8") as fh:
            fh.write("\n?>\n<p>Sorry, this page does not exist.</p>\n")  # close PHP first, as a person editing the file would
        out = run("check_project.py", d).stdout
        self.assertIn("hard-coded visible text", out)
        self.assertIn("404.php", out)
        with open(p404, "w", encoding="utf-8") as fh:
            fh.write(rd(os.path.join(ROOT, "assets", "templates", "classic-theme", "404.php")).replace("__SLUG__", "demo-classic")
                     .replace("__PREFIX__", "demo_classic").replace("__NS__", "DemoClassic"))
        self.assertNotIn("hard-coded visible text", run("check_project.py", d).stdout)

    def test_php_in_attributes_and_scripts_does_not_trigger_the_text_check(self):
        d = self.scaffold("classic-theme", "demo-classic", "--no-font")
        with open(os.path.join(d, "footer.php"), "a", encoding="utf-8") as fh:
            fh.write('\n<script>var greeting = "hello there world";</script>\n<style>.a::before{content:"hello there"}</style>\n<!-- a comment with words -->\n')
        self.assertNotIn("hard-coded visible text", run("check_project.py", d).stdout)


class ChildTheme(Tmp):
    def test_requires_a_parent(self):
        r = run("scaffold.py", "child-theme", "--name", "X Child", "--slug", "x-child", "--out", self.tmp)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--parent", r.stdout + r.stderr)

    def test_parent_must_differ_from_the_slug(self):
        r = run("scaffold.py", "child-theme", "--name", "Same", "--slug", "same-theme", "--parent", "same-theme", "--out", self.tmp)
        self.assertNotEqual(r.returncode, 0)

    def test_scaffold_has_template_header_and_passes_the_checker_without_index_php(self):
        d = self.scaffold("child-theme", "demo-child", "--parent", "twentytwentyfive")
        self.assertIn("Template: twentytwentyfive", rd(os.path.join(d, "style.css")))
        self.assertFalse(os.path.exists(os.path.join(d, "index.php")))  # inherited from the parent
        r = run("check_project.py", d)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("index.php", r.stdout)

    def test_enqueue_depends_on_the_scaffold_parent_handle_or_loads_the_parents_css(self):
        d = self.scaffold("child-theme", "demo-child", "--parent", "demo-classic")
        fn = rd(os.path.join(d, "functions.php"))
        self.assertIn("wp_style_is( 'demo-classic-style', 'enqueued' )", fn)
        self.assertIn("get_template_directory_uri() . '/style.css'", fn)
        self.assertIn("load_child_theme_textdomain( 'demo-child'", fn)


class FarsiDigits(Tmp):
    def test_block_theme_gets_a_scoped_fd_family(self):
        d = self.scaffold("block-theme", "digits-block", "--no-font", "--digits", "fa", "--fd-weights", "400,700")
        tj = json.loads(rd(os.path.join(d, "theme.json")))
        fams = {f["slug"]: f for f in tj["settings"]["typography"]["fontFamilies"]}
        self.assertIn("vazirmatn", fams)   # the default family stays: English pages keep Latin digits
        fd = fams["vazirmatn-fd"]
        self.assertEqual([f["fontWeight"] for f in fd["fontFace"]], ["400", "700"])
        self.assertEqual(fd["fontFace"][0]["src"], ["file:./assets/fonts/Vazirmatn-FD-Regular.woff2"])
        css = rd(os.path.join(d, "style.css"))
        self.assertIn("html:lang(fa) body", css)
        self.assertIn(".digits-latin", css)
        self.assertNotIn("letter-spacing", css)

    def test_classic_theme_gets_font_faces_and_a_scoped_variable(self):
        d = self.scaffold("classic-theme", "digits-classic", "--no-font", "--digits", "fa")
        css = rd(os.path.join(d, "style.css"))
        self.assertEqual(css.count('font-family: "Vazirmatn FD";'), 3)  # default weights 400, 500, 700
        self.assertIn("html:lang(fa) {\n\t--font-body:", css)
        self.assertIn("Vazirmatn-FD-Medium.woff2", css)

    def test_latin_is_the_default_and_adds_nothing(self):
        d = self.scaffold("block-theme", "digits-off", "--no-font")
        self.assertNotIn("vazirmatn-fd", rd(os.path.join(d, "theme.json")))
        self.assertNotIn("Vazirmatn FD", rd(os.path.join(d, "style.css")))

    def test_result_passes_the_checker(self):
        d = self.scaffold("block-theme", "digits-ok", "--no-font", "--digits", "fa")
        status = run("i18n_tool.py", "status", d, "--lang", "fa_IR")
        self.assertNotIn("UNTRANSLATED", status.stdout, status.stdout)  # 'Vazirmatn FD' is in the glossary

    def test_bad_weights_are_rejected(self):
        for bad in ("450", "abc", ""):
            r = run("scaffold.py", "block-theme", "--name", "W", "--slug", "w-theme", "--out", self.tmp, "--no-font", "--digits", "fa", "--fd-weights", bad)
            self.assertNotEqual(r.returncode, 0, bad)

    def test_fd_weights_are_extracted_by_name_from_the_npm_package(self):
        import scaffold
        members = {"package/fonts/webfonts/Vazirmatn[wght].woff2": b"VF", "package/OFL.txt": b"OFL",
                   "package/misc/Farsi-Digits/fonts/webfonts/Vazirmatn-FD-Regular.woff2": b"FD400",
                   "package/misc/Farsi-Digits/fonts/webfonts/Vazirmatn-FD-Bold.woff2": b"FD700"}

        def fake_run(cmd, cwd=None, **kw):
            with tarfile.open(os.path.join(cwd, "vazirmatn-9.tgz"), "w:gz") as tf:
                for name, data in members.items():
                    ti = tarfile.TarInfo(name)
                    ti.size = len(data)
                    tf.addfile(ti, io.BytesIO(data))
            return subprocess.CompletedProcess(cmd, 0)

        dest = os.path.join(self.tmp, "fonts")
        with mock.patch.object(scaffold.shutil, "which", return_value="npm"), mock.patch.object(scaffold.subprocess, "run", side_effect=fake_run):
            ok, msg = scaffold.fetch_vazirmatn(dest, (400, 700))
        self.assertTrue(ok, msg)
        self.assertEqual(sorted(os.listdir(dest)), ["OFL.txt", "Vazirmatn-FD-Bold.woff2", "Vazirmatn-FD-Regular.woff2", "Vazirmatn-VF.woff2"])
        self.assertEqual(rd(os.path.join(dest, "OFL.txt")), "OFL")


class PluralSeeding(Tmp):
    def test_glossary_list_seeds_both_plural_forms(self):
        d = self.scaffold("classic-theme", "plural-demo", "--no-font")
        po = rd(os.path.join(d, "languages", "fa_IR.po"))
        self.assertIn('msgid_plural "%s comments"', po)
        self.assertIn("msgstr[0] \"%s دیدگاه\"", po)
        self.assertIn("msgstr[1] \"%s دیدگاه\"", po)
        import gettext
        with open(os.path.join(d, "languages", "fa_IR.mo"), "rb") as fh:
            tr = gettext.GNUTranslations(fh)
        self.assertEqual(tr.ngettext("%s comment", "%s comments", 3), "%s دیدگاه")


MOTION = os.path.join(ROOT, "assets", "motion")


def css_rules(text):
    """(selector, body) pairs of a stylesheet, comments removed, at-rule wrappers flattened (good enough for these checks)."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return [(m.group(1).strip(), m.group(2)) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", text)]


class MotionModule(Tmp):
    """Structure of the opt-in motion module. What it does in a browser is checked by hand/benchmarks, not here."""

    def test_classic_theme_gets_the_module_and_stays_clean(self):
        d = self.scaffold("classic-theme", "mo-classic", "--no-font", "--motion")
        for f in ("assets/motion/motion.css", "assets/motion/motion.js", "inc/motion.php"):
            self.assertTrue(os.path.isfile(os.path.join(d, f)), f)
        fn = rd(os.path.join(d, "functions.php"))
        self.assertEqual(fn.count("inc/motion.php"), 1)
        php = rd(os.path.join(d, "inc", "motion.php"))
        self.assertNotIn("__PREFIX__", php)
        self.assertNotIn("__SLUG__", php)
        self.assertIn("function mo_classic_motion_options", php)
        r = run("check_project.py", d)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 error(s), 0 warning(s)", r.stdout)

    def test_block_theme_gets_the_module(self):
        d = self.scaffold("block-theme", "mo-block", "--no-font", "--motion")
        self.assertIn("inc/motion.php", rd(os.path.join(d, "functions.php")))
        self.assertTrue(os.path.isfile(os.path.join(d, "assets", "motion", "motion.js")))
        r = run("check_project.py", d)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_off_by_default_and_ignored_for_child_themes(self):
        d = self.scaffold("classic-theme", "mo-plain", "--no-font")
        self.assertFalse(os.path.exists(os.path.join(d, "assets", "motion")))
        self.assertNotIn("motion", rd(os.path.join(d, "functions.php")))
        r = run("scaffold.py", "child-theme", "--name", "Mo Child", "--slug", "mo-child", "--parent", "mo-plain",
                "--out", self.tmp, "--motion")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ignored for child-theme", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "mo-child", "assets", "motion")))

    def test_hidden_states_exist_only_under_has_motion(self):
        """Content must stay visible without JavaScript: every rule that hides something is gated by html.has-motion."""
        hiding = re.compile(r"opacity\s*:\s*0\s*;|clip-path\s*:\s*inset\(0 100%|clip-path\s*:\s*inset\(0 0 0 100%")
        bad = []
        for sel, body in css_rules(rd(os.path.join(MOTION, "motion.css"))):
            if sel in ("from", "to") or sel.endswith("%"):
                continue  # keyframe steps (the preloader's own fade-out)
            if hiding.search(body) and "has-motion" not in sel and ".mo-cursor" not in sel and ".mo-preloader" not in sel:
                bad.append(sel)
        self.assertEqual(bad, [])

    def test_every_horizontal_offset_goes_through_the_direction_variable(self):
        css = re.sub(r"/\*.*?\*/", "", rd(os.path.join(MOTION, "motion.css")), flags=re.S)
        for m in re.finditer(r"translate\s*:\s*([^;]+);", css):
            first = m.group(1).split()[0]
            if first not in ("0", "none"):
                self.assertIn("--mo-dir", m.group(1), m.group(0))
        for m in re.finditer(r"translateX\(([^;]+)\)", css):
            self.assertIn("--mo-dir", m.group(0))
        self.assertIn('[dir="rtl"]', css)
        self.assertIn("--mo-dir: -1", css)

    def test_stylesheet_has_no_physical_left_right(self):
        css = re.sub(r"/\*.*?\*/", "", rd(os.path.join(MOTION, "motion.css")), flags=re.S)
        physical = re.findall(r"(?:margin|padding|border)-(?:left|right)|(?:^|[;{\s])(?:left|right)\s*:|text-align\s*:\s*(?:left|right)|float\s*:", css)
        self.assertEqual(physical, [])

    def test_reduced_motion_is_handled_in_css_js_and_the_inline_script(self):
        self.assertIn("prefers-reduced-motion: reduce", rd(os.path.join(MOTION, "motion.css")))
        js = rd(os.path.join(MOTION, "motion.js"))
        self.assertIn("prefers-reduced-motion: reduce", js)
        self.assertIn("elementor-(editor-active|editor-preview)", js)
        php = rd(os.path.join(MOTION, "motion.php"))
        self.assertIn("prefers-reduced-motion: reduce", php)
        self.assertIn("elementor-preview", php)
        self.assertIn("is_customize_preview", php)

    def test_persian_text_is_never_split_into_letters(self):
        js = rd(os.path.join(MOTION, "motion.js"))
        m = re.search(r"NON_LATIN_SAFE = .*?return (/.*?/u);", js, re.S)
        self.assertTrue(m, "letter splitting must be guarded by a script allow-list")
        allow = m.group(1)
        self.assertIn("Script=Latin", allow)
        self.assertNotIn("Arabic", allow)
        self.assertIn("canSplitChars", js)
        self.assertIn("Intl.NumberFormat", js)
        self.assertIn("Intl.Segmenter", js)

    def test_script_is_deferred_and_the_heavy_options_are_off(self):
        php = rd(os.path.join(MOTION, "motion.php"))
        self.assertIn("'strategy'  => 'defer'", php)
        for key in ("preloader", "cursor", "smooth_anchors"):
            self.assertRegex(php, r"'%s'\s*=>\s*false" % key)
        self.assertIn("'enabled'        => true", php)

    def test_demo_page_only_uses_classes_the_module_defines(self):
        demo = rd(os.path.join(MOTION, "demo.html"))
        used = set(re.findall(r"\bmo-[a-z0-9-]+", demo))
        defined = rd(os.path.join(MOTION, "motion.css")) + rd(os.path.join(MOTION, "motion.js"))
        for cls in sorted(used):
            self.assertIn(cls, defined, cls)


if __name__ == "__main__":
    unittest.main()
