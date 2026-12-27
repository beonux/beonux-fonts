"""Open every font and check its identity, credit, licence and characters."""
import csv
import subprocess
import tempfile
import unittest
from pathlib import Path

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
                self.assertIn("Copyright" if "Copyright" in names.getDebugName(0) else "(c)", names.getDebugName(0))
                self.assertTrue((path.parent / "OFL.txt").is_file())

    def test_language_fonts_credit_their_source(self):
        """Each one says which design it comes from, under the name in the list."""
        with (ROOT / "scripts/script-fonts.tsv").open(encoding="utf-8", newline="") as table:
            families = [row[0] for row in csv.reader(table, delimiter="\t")]
        for family in families:
            path = FONTS / "beonux-sans-languages" / (family.replace(" ", "") + ".ttf")
            with self.subTest(font=family), TTFont(path, lazy=True) as font:
                self.assertEqual(font["name"].getDebugName(1), family)
                self.assertRegex(font["name"].getDebugName(10), r"^Adapted from Noto .+ for Beonux Sans\.$")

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
            families = {"beonux-sans", "beonux-sans-mono", "beonux-sans-languages", "beonux-edition", "beonux-display"}
            self.assertEqual({p.name for p in (share / "fonts").iterdir()}, families)
            self.assertEqual({p.parent.name for p in (share / "licenses").rglob("OFL.txt")}, families)
            self.assertEqual(len(list(share.rglob("*.ttf"))), 182)
            self.assertEqual([p.name for p in (share / "fonts/beonux-display").iterdir()], ["beonux-display-variable.ttf"])


if __name__ == "__main__":
    unittest.main()
