"""The program that hands the measurements of every font to Lean, on small fonts and with a stand-in for Lean."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont
from programs import (
    ENDINGS,
    FONTS,
    display_tree,
    first_on_path,
    load,
    small,
    stand_in,
    start,
)

LAKE = 'echo "$PWD: $*" >> "${0%/*}/log"\n[ ! -e "${0%/*}/refuse-$1" ]'

MINOR = (5 ** .5 - 1) / 2


def on_step(step, wide, high, both, product, area):
    """Whether a corner is as full as this step of phi makes it, within 3/10 of a unit along its two sides."""
    part = 1 - MINOR ** step
    empty = wide * high * (1 + 3 * (part * both + part ** 2 * product) / 1e6) / 20
    return abs(empty - area) <= .3 * (wide + high)


def golden_opening(power, stroke, opening):
    """Whether an x is as open as its stroke asks for, within a unit, and by 26 units at least."""
    return power in (3, 5) and abs(opening - max(stroke * MINOR ** power, 26000)) <= 1000


# What Typography.lean says of each rule, in plain numbers.
RULES = {
    "nearestGoldenMinor": lambda em, side: side == round(em * MINOR),
    "latinCaseMetrics": lambda letters, *least: letters == 52 and min(least) > 0,
    "fullerCorner": lambda step, *corner: on_step(step, *corner),
    "goldenCorner": lambda *corner: [on_step(step, *corner) for step in (3, 4, 5)] == [False, True, False],
    "goldenOpening": golden_opening,
    "sameLine": lambda *line: line[:4] == line[4:],
}


class TestProve(unittest.TestCase):
    """Each test changes one thing in a small tree of fonts."""

    @classmethod
    def setUpClass(cls):
        """Gather a few letters of every font that must be there, and one language."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name).resolve()
        cls.fonts = cls.root / "fonts"
        shutil.copytree(display_tree() / "fonts", cls.fonts)
        shutil.copytree(FONTS / "beonux-lettering", cls.fonts / "beonux-lettering")
        shutil.copytree(FONTS / "beonux-edition", cls.fonts / "beonux-edition")
        for ending in ENDINGS:
            for name in (f"beonux-sans/beonux-sans-caption{ending}", f"beonux-sans/beonux-sans-compact{ending}",
                         f"beonux-serif/beonux-serif{ending}", f"beonux-serif/beonux-serif-display{ending}"):
                small(FONTS / f"{name}.ttf", cls.fonts / f"{name}.ttf")
        cls.language = cls.fonts / "beonux-sans-languages/BeonuxSansBuhid.ttf"
        cls.language.parent.mkdir()
        shutil.copy(FONTS / "beonux-sans-languages/BeonuxSansBuhid.ttf", cls.language)
        (cls.root / "proofs").mkdir()

    def setUp(self):
        """Put the stand-in for Lean first on the path."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tools, self.certificate = Path(folder.name) / "bin", Path(folder.name) / "Facts.lean"
        stand_in(self.tools, "lake", LAKE)
        path = first_on_path(self.tools)
        path.start()
        self.addCleanup(path.stop)

    def prove(self, *folders):
        """Run the program on the small tree."""
        return start("prove-fonts", *folders, "--certificate", self.certificate, root=self.root)

    def test_every_font_is_measured(self):
        """Each file has its digest and its facts in what Lean reads, and Lean is asked to build and to check."""
        said = self.prove()
        text = self.certificate.read_text(encoding="utf-8")
        paths = [p for p in self.fonts.rglob("*") if p.suffix in {".otf", ".ttf", ".woff2"}]
        self.assertEqual(set(re.findall(r"^-- (\S+) [0-9a-f]{64}$", text, re.MULTILINE)), {p.name for p in paths})
        self.assertIn(f"Lean verified {len(paths)} distributed files", said)
        facts = re.findall(r"^example : (\w+) (.+) = true := by decide$", text, re.MULTILINE)
        self.assertEqual({rule for rule, _ in facts}, set(RULES))
        self.assertEqual([fact for fact in facts if not RULES[fact[0]](*map(int, fact[1].split()))], [])
        corners = [sum(rule == name for rule, _ in facts) for name in ("goldenCorner", "fullerCorner")]
        self.assertGreater(corners[0], corners[1])
        log = (self.tools / "log").read_text(encoding="utf-8").splitlines()
        self.assertEqual(log[0], f"{self.root}/proofs: build BeonuxFontsProofs.Typography")
        self.assertRegex(log[1], r"/proofs: env lean /.+/FontMeasurements\.lean$")

    def test_a_refusal_of_lean_is_a_failure(self):
        """No certificate is written for facts that Lean does not accept."""
        (self.tools / "refuse-env").touch()
        with self.assertRaises(subprocess.CalledProcessError):
            self.prove()
        self.assertFalse(self.certificate.exists())

    def test_a_missing_font_is_a_failure(self):
        """A font that is not there cannot pass."""
        path = self.fonts / "beonux-edition/beonux-edition.ttf"
        path.rename(self.root / "aside")
        self.addCleanup((self.root / "aside").rename, path)
        with self.assertRaisesRegex(ValueError, "Missing required release files: .'beonux-edition.ttf'"):
            self.prove()

    def test_another_font_under_the_same_name_is_a_failure(self):
        """A copy elsewhere must have the same bytes. The same bytes are measured once."""
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "beonux-sans-languages" / self.language.name
            copy.parent.mkdir()
            shutil.copy(self.language, copy)
            files, binaries = map(int, re.findall(r"(\d+) dist", self.prove(folder)))
            self.assertEqual(files, binaries + 1)
            with TTFont(self.language) as font:
                font["head"].fontRevision = 2
                font.save(copy)
            with self.assertRaisesRegex(ValueError, "Different bytes for the same release filename"):
                self.prove(folder)

    def test_a_language_font_with_latin_letters_is_a_failure(self):
        """It would take the place of Beonux Sans in a sentence."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "beonux-sans-languages/BeonuxSansBuhid.ttf"
            path.parent.mkdir()
            shutil.copy(self.fonts / "beonux-sans/beonux-sans.ttf", path)
            with self.assertRaisesRegex(ValueError, "would replace letters of Beonux Sans"):
                list(load("prove-fonts").statements(path))

    def test_a_script_size_that_changes_with_the_weight_is_a_failure(self):
        """Lean checks one size, so it must be the size of every weight."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "beonux-sans.ttf"
            with TTFont(self.fonts / "beonux-sans/beonux-sans.ttf") as font:
                font["MVAR"].table.ValueRecord[0].ValueTag = "sbxs"
                font.save(path)
            with self.assertRaisesRegex(ValueError, "varies the certified script size"):
                list(load("prove-fonts").statements(path))


if __name__ == "__main__":
    unittest.main()
