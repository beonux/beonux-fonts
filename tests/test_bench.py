"""The benchmark names every family that has fonts, and leaves the other folders out."""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from programs import FONTS, start


class TestBench(unittest.TestCase):
    """On a small tree, so that no time of a real run matters."""

    def test_the_readme_gives_the_real_number_and_size_of_the_fonts(self):
        """Both are counted from the files, so neither can grow unseen."""
        readme = (FONTS.parent / "README.md").read_text(encoding="utf-8")
        fonts = [path for path in FONTS.rglob("*") if path.suffix in {".ttf", ".otf", ".woff2"}]
        size = sum(path.stat().st_size for path in fonts if path.parent.name == "beonux-sans-languages") / 1e6
        self.assertEqual(re.findall(r"\| ([\d,]+) files \|", readme), [f"{len(fonts):,}"])
        self.assertEqual(re.findall(r"emoji fonts \| (\d+) MB \|", readme), [f"{size:.0f}"])

    def test_each_family_gets_one_line(self):
        """With the number of fonts and how much room they take."""
        with tempfile.TemporaryDirectory() as folder:
            for name in ("beonux-edition", "empty"):
                (Path(folder) / name).mkdir()
            (Path(folder) / "SHA256SUMS").touch()
            font = min((FONTS / "beonux-edition").glob("*.ttf"))
            shutil.copy(font, Path(folder) / "beonux-edition")
            (line,) = start("bench", folder).splitlines()
        self.assertRegex(line, r"^  beonux-edition +1 fonts +0\.\d\d MB   median +[\d.]+ ms   slowest +[\d.]+ ms$")
