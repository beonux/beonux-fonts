"""Check the pinned list of language designs without opening a font."""
import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = r"^https://raw\.githubusercontent\.com/google(fonts/noto-emoji|/fonts)/[0-9a-f]{40}/"


class TestSources(unittest.TestCase):
    """Every language font has one pinned source."""

    def setUp(self):
        """Read the list once for each test."""
        with (ROOT / "scripts/script-fonts.tsv").open(encoding="utf-8", newline="") as table:
            self.rows = list(csv.reader(table, delimiter="\t"))

    def test_every_design_is_pinned(self):
        """Every address names a commit and every file a digest."""
        self.assertEqual(len({row[0] for row in self.rows}), len(self.rows))
        for family, address, digest in self.rows:
            self.assertRegex(family, r"^Beonux Sans [A-Z]")
            self.assertRegex(address, ADDRESS)
            self.assertRegex(digest, r"^[0-9a-f]{64}$")

    def test_the_folder_holds_exactly_the_listed_fonts(self):
        """No font is missing and none is unaccounted for."""
        listed = {row[0].replace(" ", "") + ".ttf" for row in self.rows}
        held = {path.name for path in (ROOT / "fonts/beonux-sans-languages").glob("*.ttf")}
        self.assertEqual(held, listed)


if __name__ == "__main__":
    unittest.main()
