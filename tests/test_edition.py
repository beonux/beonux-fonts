"""The brand lettering: Beonux Edition, the script sizes of the original drawings, and the record of all fonts."""
import shutil
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from programs import FONTS, ROOT, load, start

LETTERING = "fonts/beonux-lettering"


class InFolder(unittest.TestCase):
    """Each test has an empty folder of its own."""

    def setUp(self):
        """Make the folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)


class TestEdition(InFolder):
    """The build script, run from its first line."""

    def test_the_three_files_are_those_of_the_release(self):
        """Byte for byte: for the system, for websites and for print."""
        start("build-edition-font", self.root / "new")
        for name in ("beonux-edition/beonux-edition.ttf", "web/beonux-edition.woff2", "print/BeonuxEdition-SemiBold.ttf"):
            built = self.root / "new" / Path(name).name
            self.assertEqual(built.read_bytes(), (FONTS / name).read_bytes(), name)

    def test_a_stroke_without_a_length_is_a_dot(self):
        """The two dots of an accent are drawn so."""
        pen = TTGlyphPen(None)
        load("build-edition-font").stroke(pen, (100, 44), (100, 44), 30)
        dot = pen.glyph()
        dot.recalcBounds(None)
        self.assertEqual((dot.xMin, dot.yMin, dot.xMax, dot.yMax), (70, 14, 130, 74))


class TestLettering(InFolder):
    """The script that gives the original lettering its script sizes."""

    def test_the_sizes_are_written_once(self):
        """A lost size comes back, files of other kinds stay, and a second run changes nothing."""
        folder = self.root / LETTERING
        folder.mkdir(parents=True)
        for name in ("beonux-display-bold.otf", "beonux-display-bold.ttf", "OFL.txt"):
            shutil.copy(ROOT / LETTERING / name, folder)
        for path in folder.glob("*.?tf"):
            with TTFont(path, recalcTimestamp=False) as font:
                font["OS/2"].ySubscriptXSize = 1
                font.save(path)
        start("type_proportions", root=self.root)
        for path in folder.glob("*.?tf"):
            with TTFont(path) as font:
                self.assertEqual(font["OS/2"].ySubscriptXSize, 618, path.name)
        after = {path.name: path.read_bytes() for path in folder.iterdir()}
        start("type_proportions", root=self.root)
        self.assertEqual({path.name: path.read_bytes() for path in folder.iterdir()}, after)
        self.assertEqual(after["OFL.txt"], (ROOT / LETTERING / "OFL.txt").read_bytes())


class TestChecksums(InFolder):
    """The record that `make check` and `make reproduce` compare with."""

    def test_a_changed_font_is_found(self):
        """The record lists fonts only, in order, and one changed byte is a fault until it is written again."""
        fonts = self.root / "fonts"
        for name in ("b/two.woff2", "a/one.ttf", "a/OFL.txt"):
            (fonts / name).parent.mkdir(parents=True, exist_ok=True)
            (fonts / name).write_text(name, encoding="utf-8")
        self.assertEqual(start("checksums", root=self.root), "2 fonts recorded.\n")
        self.assertEqual((fonts / "SHA256SUMS").read_text(encoding="utf-8"), "".join(
            f"{sha256(name.encode()).hexdigest()}  {name}\n" for name in ("a/one.ttf", "b/two.woff2")))
        self.assertEqual(start("checksums", "--check", root=self.root), "2 fonts recorded.\n")
        (fonts / "a/one.ttf").write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "make fonts"):
            start("checksums", "--check", root=self.root)
        start("checksums", root=self.root)
        start("checksums", "--check", root=self.root)


if __name__ == "__main__":
    unittest.main()
