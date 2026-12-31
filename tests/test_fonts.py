"""Open every font and check its identity, credit, licence and characters."""
import csv
import itertools
import subprocess
import tempfile
import unicodedata
import unittest
from pathlib import Path

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "fonts"


class TestFonts(unittest.TestCase):
    """What a person sees in a font menu and what the licence asks for."""

    def test_every_font_is_a_beonux_font_under_the_open_font_license(self):
        """Names never use another family, and each folder carries its licence."""
        for path in sorted(p for p in FONTS.rglob("*") if p.suffix in {".otf", ".ttf", ".woff2"}):
            with self.subTest(font=path.name), TTFont(path, lazy=True) as font:
                names = font["name"]
                self.assertTrue(names.getDebugName(1).lower().startswith("beonux"), names.getDebugName(1))
                self.assertIn("Open Font License", names.getDebugName(13))
                self.assertRegex(names.getDebugName(0), r"Copyright|\(c\)|©")
                self.assertTrue((path.parent / "OFL.txt").is_file())

    def test_the_name_beonux_is_reserved(self):
        """A changed copy of a font needs a name of its own. Each licence says so above its terms, for each work of ours."""
        for path in (ROOT / "fonts").glob("*/OFL.txt"):
            ours = [line for line in path.read_text(encoding="utf-8").splitlines() if "Beonux Project Authors" in line]
            self.assertTrue(ours, path)
            for line in ours:
                self.assertTrue(line.endswith("with Reserved Font Name 'Beonux'."), f"{path}: {line}")

    def test_language_fonts_credit_their_source(self):
        """Each one says which design it comes from, under the name in the list."""
        with (ROOT / "scripts/script-fonts.tsv").open(encoding="utf-8", newline="") as table:
            families = [row[0] for row in csv.reader(table, delimiter="\t")]
        for family in families:
            path = FONTS / "beonux-sans-languages" / (family.replace(" ", "") + ".ttf")
            with self.subTest(font=family), TTFont(path, lazy=True) as font:
                self.assertEqual(font["name"].getDebugName(1), family)
                self.assertRegex(font["name"].getDebugName(10), r"^Adapted from Noto .+ for Beonux Sans\.$")

    def test_every_font_may_be_embedded(self):
        """The licence sets no limit, and a program that reads one here refuses to put the font into a PDF."""
        paths = [path for path in FONTS.rglob("*") if path.suffix in {".ttf", ".otf", ".woff2"}]
        self.assertGreater(len(paths), 200)
        for path in paths:
            with self.subTest(font=path.name), TTFont(path, lazy=True) as font:
                self.assertEqual(font["OS/2"].fsType, 0)

    def test_mono_characters_share_one_width(self):
        """Columns line up in a terminal."""
        for path in (FONTS / "beonux-sans-mono").glob("*.ttf"):
            with self.subTest(font=path.name), TTFont(path) as font:
                self.assertEqual({font["hmtx"][name][0] for name in font.getBestCmap().values()}, {1229})

    def test_install_copies_only_the_system_fonts(self):
        """The brand lettering is part of the system. Web and print files stay out."""
        with tempfile.TemporaryDirectory() as stage:
            subprocess.run(["make", "-s", "install", f"DESTDIR={stage}"], cwd=ROOT, check=True)
            share = Path(stage) / "usr/share"
            families = {"beonux-sans", "beonux-sans-mono", "beonux-sans-languages", "beonux-edition", "beonux-display",
                        "beonux-serif"}
            self.assertEqual({p.name for p in (share / "fonts").iterdir()}, families)
            self.assertEqual({p.parent.name for p in (share / "licenses").rglob("OFL.txt")}, families)
            self.assertEqual(len(list(share.rglob("*.ttf"))), 195)
            self.assertEqual({p.name for p in (share / "fonts/beonux-display").iterdir()},
                             {"beonux-display.ttf", "beonux-display-italic.ttf"})

    def test_every_installed_font_goes_away_again(self):
        """A file of somebody else in the same place stays."""
        with tempfile.TemporaryDirectory() as stage:
            theirs = Path(stage) / "usr/local/share/fonts/theirs.ttf"
            theirs.parent.mkdir(parents=True)
            theirs.write_text("theirs")
            for word in ("install", "uninstall"):
                subprocess.run(["make", "-s", word, f"DESTDIR={stage}", "PREFIX=/usr/local"], cwd=ROOT, check=True)
                files = [path for path in Path(stage).rglob("*") if path.is_file()]
                self.assertEqual(len(files) == 1, word == "uninstall")
            self.assertEqual(files, [theirs])

    def test_display_can_take_the_place_of_beonux_sans(self):
        """The same characters and the same widths, so that a title never breaks in another place."""
        for ending in ("", "-italic"):
            with (TTFont(FONTS / f"beonux-display/beonux-display{ending}.ttf") as display,
                  TTFont(FONTS / f"beonux-sans/beonux-sans{ending}.ttf") as sans):
                self.assertEqual(display.getBestCmap(), sans.getBestCmap())
                for weight in (100, 400, 650, 900):
                    ours = display.getGlyphSet(location={"wght": weight})
                    theirs = sans.getGlyphSet(location={"wght": weight, "opsz": 32})
                    for name in display.getBestCmap().values():
                        self.assertAlmostEqual(ours[name].width, theirs[name].width, delta=1, msg=(weight, name))

    def test_the_web_files_of_display_are_the_same_font(self):
        """A website shows the letters that Lean checked."""
        for ending in ("", "-italic"):
            with (TTFont(FONTS / f"beonux-display/beonux-display{ending}.ttf") as font,
                  TTFont(FONTS / f"web/beonux-display{ending}.woff2") as web):
                self.assertEqual(web.getBestCmap(), font.getBestCmap())
                self.assertEqual(web["hmtx"].metrics, font["hmtx"].metrics)
                for name in font.getGlyphOrder():
                    self.assertEqual(web["glyf"][name], font["glyf"][name], name)
                    self.assertEqual(web["gvar"].variations.get(name), font["gvar"].variations.get(name), name)

    def test_display_has_nine_named_weights(self):
        """Every app lists all nine, and each is darker than the one before."""
        names = ["Ultralight", "Thin", "Light", "Regular", "Medium", "Semibold", "Bold", "Heavy", "Black"]
        for ending, last in (("", ""), ("-italic", " Italic")):
            with TTFont(FONTS / f"beonux-display/beonux-display{ending}.ttf") as font:
                found = [(font["name"].getDebugName(i.subfamilyNameID), i.coordinates) for i in font["fvar"].instances]
                wanted = [((name + last).replace("Regular Italic", "Italic"), {"wght": step * 100})
                          for step, name in enumerate(names, 1)]
                self.assertEqual(found, wanted)
                self.assertEqual(font["name"].getDebugName(1), "Beonux Display")
                ink = []
                for _, place in found:
                    pen = AreaPen(font.getGlyphSet(location=place))
                    for letter in "Hamburgefonstiv":
                        pen.glyphSet[letter].draw(pen)
                    ink.append(abs(pen.value))
                steps = [dark / light for light, dark in itertools.pairwise(ink)]
                self.assertGreater(min(steps), 1.07, steps)

    def test_the_left_edge_of_every_letter_is_the_one_in_the_table(self):
        """FreeType moves a letter whose edge is another one."""
        for path in sorted((FONTS / "beonux-display").glob("*.ttf")):
            with TTFont(path) as font:
                wrong = [n for n in font.getGlyphOrder() if font["hmtx"][n][1] != getattr(font["glyf"][n], "xMin", 0)]
                self.assertEqual(wrong, [], path.name)

    def test_only_the_latin_x_of_display_is_open(self):
        """X and x have four arms. The Greek and Cyrillic letters and the multiplication sign stay whole."""
        for ending in ("", "-italic"):
            with (TTFont(FONTS / f"beonux-display/beonux-display{ending}.ttf") as display,
                  TTFont(FONTS / f"beonux-sans/beonux-sans{ending}.ttf") as sans):
                counts = []
                for font in (display, sans):
                    pen = DecomposingRecordingPen(font.getGlyphSet())
                    counts.append([])
                    for char in "Xx\u03a7\u03c7\u0425\u0445\u00d7":
                        pen.value = []
                        pen.glyphSet[font.getBestCmap()[ord(char)]].draw(pen)
                        counts[-1].append(sum(operation == "closePath" for operation, _ in pen.value))
                self.assertEqual(counts[0][:2], [4, 4])
                self.assertEqual(counts[0][2:], counts[1][2:])

    def cut_letters(self, font):
        """The letters that are an x with four arms, or have one in them."""
        names, glyphs = font.getBestCmap(), font["glyf"]
        arms = {names[ord("x")], names[ord("X")]}
        cut = {code for code, name in names.items() if arms & {name, *glyphs[name].getComponentNames(glyphs)}}
        return {code for code in cut if unicodedata.category(chr(code)) in ("Lu", "Ll")}

    def test_display_only_cuts_x_and_has_every_currency(self):
        """The cut is our one signature: x and X, also with accents, and no other letter."""
        for ending in ("", "-italic"):
            with TTFont(FONTS / f"beonux-display/beonux-display{ending}.ttf") as font:
                names, letters = font.getBestCmap(), self.cut_letters(font)
                self.assertEqual({unicodedata.normalize("NFD", chr(code))[0] for code in letters}, {"x", "X"})
                self.assertTrue({ord(c) for c in "xX\u1e8a\u1e8b\u1e8c\u1e8d"} <= letters)
                self.assertEqual([c for c in "$\u00a2\u00a3\u00a5\u20ac\u20b9\u20bd\u20a9\u20bf\u20ba\u20ab\u20b4\u20aa\u20a6" if ord(c) not in names], [])

    def test_normal_text_has_a_whole_x(self):
        """The cut belongs to titles. Everywhere else x is one piece, and the same as the Cyrillic letter beside it."""
        text = [*(FONTS / "beonux-sans").glob("*.ttf"), *(FONTS / "beonux-sans-mono").glob("*.ttf"),
                *(FONTS / "web").glob("beonux-sans*.woff2"), *(FONTS / "print").glob("BeonuxSans-*.ttf")]
        self.assertGreater(len(text), 15)
        for path in sorted(text):
            with self.subTest(path.name), TTFont(path) as font:
                names, glyphs = font.getBestCmap(), font.getGlyphSet()
                for latin, cyrillic in ("xх", "XХ"):
                    drawn = []
                    for char in (latin, cyrillic):
                        pen = DecomposingRecordingPen(glyphs)
                        glyphs[names[ord(char)]].draw(pen)
                        drawn.append(pen.value)
                    self.assertEqual(sum(operation == "closePath" for operation, _ in drawn[0]), 1, latin)
                    self.assertEqual(*drawn)

    def test_reading_text_keeps_its_proportions(self):
        """The heights of Inter 4.1, on its grid of 2048, so that text set in Inter does not move."""
        for path in sorted((FONTS / "beonux-sans").glob("beonux-sans*.ttf")):
            with TTFont(path, lazy=True) as font:
                self.assertEqual(font["head"].unitsPerEm, 2048)
                self.assertEqual((font["OS/2"].sxHeight, font["OS/2"].sCapHeight), (1118, 1490), path.name)
                lines = font["hhea"].ascent - font["hhea"].descent + font["hhea"].lineGap
                self.assertAlmostEqual(lines / 2048, 1.21, places=2)


if __name__ == "__main__":
    unittest.main()
