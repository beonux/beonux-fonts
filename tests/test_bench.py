"""The benchmark names every family that has fonts, and leaves the other folders out."""
import shutil
import tempfile
import unittest
from pathlib import Path

from programs import FONTS, start


class TestBench(unittest.TestCase):
    """On a small tree, so that no time of a real run matters."""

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
