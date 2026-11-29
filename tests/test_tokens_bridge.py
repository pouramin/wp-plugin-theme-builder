"""
Tests for scripts/tokens_to_theme_json.py (design tokens from ui-ux-design-engine -> theme.json).

    python -m unittest discover -s tests -v
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "tokens.flat.json")
sys.path.insert(0, SCRIPTS)
import tokens_to_theme_json as bridge  # noqa: E402

ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], capture_output=True,
                          text=True, encoding="utf-8", env=ENV)


def load(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wptb_tok_")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        r = run("scaffold.py", "block-theme", "--name", "Tok Theme", "--slug", "tok-theme", "--out", self.tmp,
                "--no-font", "--name-fa", "نام", "--description-fa", "توضیح")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.theme = os.path.join(self.tmp, "tok-theme")
        self.tj = os.path.join(self.theme, "theme.json")

    def apply(self, tokens=FIXTURE, *extra):
        return run("tokens_to_theme_json.py", tokens, "--theme", self.theme, *extra)

    def write_tokens(self, mutate):
        data = copy.deepcopy(load(FIXTURE))
        mutate(data)
        p = os.path.join(self.tmp, "t.json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        return p


class Output(Base):
    def test_palette_comes_from_the_light_roles_and_keeps_scaffold_slugs(self):
        r = self.apply()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pal = {e["slug"]: e["color"] for e in load(self.tj)["settings"]["color"]["palette"]}
        light = load(FIXTURE)["light"]
        self.assertEqual(pal["base"], light["color.bg.canvas"])
        self.assertEqual(pal["contrast"], light["color.text.primary"])
        self.assertEqual(pal["primary"], light["color.accent.default"])
        self.assertEqual(pal["secondary"], light["color.bg.subtle"])
        for slug in ("base", "contrast", "primary", "secondary"):  # used by the scaffold's templates and patterns
            self.assertIn(slug, pal)

    def test_dark_variation_has_dark_values_and_a_title(self):
        self.apply()
        v = load(os.path.join(self.theme, "styles", "dark.json"))
        self.assertEqual(v["title"], "Dark")
        dark = load(FIXTURE)["dark"]
        pal = {e["slug"]: e["color"] for e in v["settings"]["color"]["palette"]}
        self.assertEqual(pal["base"], dark["color.bg.canvas"])
        self.assertNotEqual(pal["base"], load(FIXTURE)["light"]["color.bg.canvas"])

    def test_no_dark_flag(self):
        self.apply(FIXTURE, "--no-dark")
        self.assertFalse(os.path.exists(os.path.join(self.theme, "styles", "dark.json")))

    def test_spacing_slugs_30_to_60_equal_the_scaffold_values(self):
        before = {s["slug"]: s["size"] for s in load(self.tj)["settings"]["spacing"]["spacingSizes"]}
        self.apply()
        after = {s["slug"]: s["size"] for s in load(self.tj)["settings"]["spacing"]["spacingSizes"]}
        for slug in ("30", "40", "50", "60"):
            self.assertEqual(after[slug], before[slug], slug)  # templates reference these slugs

    def test_clamp_font_sizes_are_marked_not_fluid(self):
        self.apply()
        sizes = {s["slug"]: s for s in load(self.tj)["settings"]["typography"]["fontSizes"]}
        self.assertIn("clamp(", sizes["display"]["size"])
        self.assertIs(sizes["display"]["fluid"], False)
        self.assertNotIn("fluid", sizes["medium"])

    def test_untouched_parts_survive(self):
        before = load(self.tj)
        self.apply()
        after = load(self.tj)
        self.assertEqual(after["settings"]["typography"]["fontFamilies"], before["settings"]["typography"]["fontFamilies"])
        self.assertEqual(after["settings"]["layout"], before["settings"]["layout"])
        self.assertEqual(after["templateParts"], before["templateParts"])
        self.assertEqual(after["styles"]["typography"]["lineHeight"], before["styles"]["typography"]["lineHeight"])

    def test_adopt_line_height_is_opt_in(self):
        self.apply(FIXTURE, "--adopt-line-height")
        body = load(FIXTURE)["light"]["typography.body"]["lineHeight"]
        self.assertEqual(load(self.tj)["styles"]["typography"]["lineHeight"], str(body))

    def test_idempotent(self):
        self.apply()
        first = (rd(self.tj), rd(os.path.join(self.theme, "styles", "dark.json")))
        self.apply()
        second = (rd(self.tj), rd(os.path.join(self.theme, "styles", "dark.json")))
        self.assertEqual(first, second)

    def test_dry_run_writes_nothing(self):
        before = rd(self.tj)
        r = self.apply(FIXTURE, "--dry-run")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(rd(self.tj), before)
        self.assertFalse(os.path.exists(os.path.join(self.theme, "styles")))

    def test_accepts_the_generator_output_folder(self):
        folder = os.path.join(self.tmp, "gen")
        os.makedirs(folder)
        shutil.copy(FIXTURE, folder)
        self.assertEqual(self.apply(folder).returncode, 0)

    def test_result_passes_the_skills_own_checker_after_i18n(self):
        self.apply()
        run("i18n_tool.py", "all", self.theme, "--lang", "fa_IR")
        status = run("i18n_tool.py", "status", self.theme, "--lang", "fa_IR")
        self.assertNotIn("UNTRANSLATED", status.stdout, status.stdout)  # glossary covers every generated name
        self.assertEqual(run("check_project.py", self.theme).returncode, 0)


class Guards(Base):
    def test_low_contrast_blocks_writing(self):
        def worsen(d):
            d["dark"]["color.text.primary"] = d["dark"]["color.bg.canvas"]
        before = rd(self.tj)
        r = self.apply(self.write_tokens(worsen))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("FAIL dark: contrast on base", r.stdout)
        self.assertEqual(rd(self.tj), before)
        self.assertFalse(os.path.exists(os.path.join(self.theme, "styles", "dark.json")))

    def test_allow_low_contrast_overrides(self):
        def worsen(d):
            d["light"]["color.text.secondary"] = d["light"]["color.bg.canvas"]
        r = self.apply(self.write_tokens(worsen), "--allow-low-contrast")
        self.assertEqual(r.returncode, 0)
        self.assertIn("FAIL light", r.stdout)

    def test_missing_token_is_a_clear_error(self):
        def drop(d):
            del d["light"]["color.accent.default"]
        r = self.apply(self.write_tokens(drop))
        self.assertEqual(r.returncode, 2)
        self.assertIn("color.accent.default", r.stderr)

    def test_not_a_tokens_file(self):
        p = os.path.join(self.tmp, "x.json")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write('{"hello": 1}')
        r = self.apply(p)
        self.assertEqual(r.returncode, 2)
        self.assertIn("no 'light' theme", r.stderr)

    def test_missing_file(self):
        self.assertEqual(self.apply(os.path.join(self.tmp, "nope")).returncode, 2)


class Maths(unittest.TestCase):
    def test_contrast_reference_values(self):
        self.assertAlmostEqual(bridge.contrast("#000000", "#ffffff"), 21.0, places=1)
        self.assertAlmostEqual(bridge.contrast("#777777", "#ffffff"), 4.48, places=1)  # the classic just-failing grey
        self.assertAlmostEqual(bridge.contrast("#fff", "#fff"), 1.0, places=3)

    def test_non_hex_colour_is_rejected(self):
        with self.assertRaises(bridge.InputError):
            bridge.luminance("rgb(0 0 0)")


if __name__ == "__main__":
    unittest.main()
