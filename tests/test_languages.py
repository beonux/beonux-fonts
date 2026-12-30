"""The build of the fonts for other writing systems, on small designs in a Git repository on this computer."""
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest import mock
from urllib.parse import quote

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from programs import FONTS, small, start

NAMES = {"copyright": "Copyright 2022 The Noto Project Authors", "familyName": "Noto Sans Small", "styleName": "Regular",
         "trademark": "Noto is a trademark of Google", "licenseDescription": "SIL Open Font License"}
# What each design draws: a Latin letter, a space, a full stop in the middle, and letters of its own.
TEXT = {"Beonux Sans Bamum": "A \u00b7\ua6a0", "Beonux Sans JP": "A \u00b7\u6771", "Beonux Sans Extended": "A \u0905\u1d2c",
        "Beonux Sans Emoji": "A\U0001f5a5"}


def design(path, text, picture=False):
    """Draw a small variable font with a square for every character, or a font with pictures."""
    names = [".notdef", *(f"g{ord(char):X}" for char in text)]
    pen = TTGlyphPen(None)
    pen.moveTo((50, 0))
    for point in ((50, 536), (550, 536), (550, 0)):
        pen.lineTo(point)
    pen.closePath()
    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(names)
    builder.setupCharacterMap({ord(char): name for char, name in zip(text, names[1:])})
    builder.setupGlyf(dict.fromkeys(names, pen.glyph()))
    builder.setupHorizontalMetrics(dict.fromkeys(names, (600, 50)))
    builder.setupHorizontalHeader(ascent=1069, descent=-293)
    builder.setupNameTable(NAMES)
    builder.setupOS2()
    builder.setupPost()
    if picture:
        builder.font["CBDT"] = DefaultTable("CBDT")
        builder.font["CBDT"].data = b"pictures"
    else:
        axes = [("wght", 100, 400, 900, "Weight"), ("wdth", 62.5, 100, 100, "Width")]
        builder.setupFvar(axes[:1] if "\u6771" in text else axes, [])
        builder.font["gvar"] = newTable("gvar")
        builder.font["gvar"].version, builder.font["gvar"].reserved = 1, 0
        builder.font["gvar"].variations = {name: [] for name in names}
    path.parent.mkdir(parents=True, exist_ok=True)
    builder.save(path)


def git(folder, *arguments):
    """Run Git in a folder, without the settings of the person at this computer."""
    return subprocess.run(["git", "-C", str(folder), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                           *arguments], check=True, capture_output=True, text=True).stdout.strip()


class TestLanguages(unittest.TestCase):
    """Fetch and build, as `make fonts` does."""

    @classmethod
    def setUpClass(cls):
        """Commit the designs to a repository, list them, and let Git find it in place of GitHub."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        settings = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_COUNT": "1",
                    "GIT_CONFIG_KEY_0": f"url.file://{cls.root}/hub/.insteadOf", "GIT_CONFIG_VALUE_0": "https://github.com/"}
        changed = mock.patch.dict("os.environ", settings)
        changed.start()
        cls.addClassCleanup(changed.stop)
        hub = cls.root / "hub/google/fonts.git"
        hub.mkdir(parents=True)
        for command in (["init", "-q"], ["config", "uploadpack.allowFilter", "true"],
                        ["config", "uploadpack.allowAnySHA1InWant", "true"]):
            git(hub, *command)
        cls.paths = {family: f"ofl/{family.split()[-1].lower()}/Noto[wght].ttf" for family in TEXT}
        for family, path in cls.paths.items():
            design(hub / path, TEXT[family], picture=family.endswith("Emoji"))
        git(hub, "add", ".")
        git(hub, "commit", "-q", "-m", "designs")
        commit = git(hub, "rev-parse", "HEAD")
        cls.table = "".join(
            f"{family}\thttps://raw.githubusercontent.com/google/fonts/{commit}/{quote(path)}\t"
            f"{sha256((hub / path).read_bytes()).hexdigest()}\n" for family, path in cls.paths.items())
        cls.hub, cls.list = hub, cls.root / "scripts/script-fonts.tsv"
        cls.list.parent.mkdir()
        cls.list.write_text(cls.table, encoding="utf-8")
        small(FONTS / "beonux-sans/beonux-sans.ttf", cls.root / "fonts/beonux-sans/beonux-sans.ttf", "A \u00b7")
        start("build-script-fonts", "fetch", cls.root / "sources", root=cls.root)
        # A thread can run a script that has no module name. The workers of `make fonts` are whole programs.
        with mock.patch("concurrent.futures.ProcessPoolExecutor", ThreadPoolExecutor):
            cls.said = start("build-script-fonts", "build", cls.root / "sources", cls.root / "output", root=cls.root)

    def built(self, family):
        """Open one of the built fonts, and close it after the test."""
        font = TTFont(self.root / "output" / (family.replace(" ", "") + ".ttf"))
        self.addCleanup(font.close)
        return font

    def test_every_design_arrives_unchanged(self):
        """The files have the names that the build expects, and the bytes of the pinned commit."""
        self.assertEqual({p.name for p in (self.root / "sources").iterdir()}, {f.replace(" ", "") + ".ttf" for f in TEXT})
        for family, path in self.paths.items():
            fetched = self.root / "sources" / (family.replace(" ", "") + ".ttf")
            self.assertEqual(fetched.read_bytes(), (self.hub / path).read_bytes())
        self.assertEqual(self.said, "4 fonts, 0 MB\n")

    def test_a_file_with_another_digest_is_refused(self):
        """Nothing that differs from the list is built."""
        self.addCleanup(self.list.write_text, self.table, encoding="utf-8")
        self.list.write_text(self.table[:-2] + ("1" if self.table[-2] == "0" else "0") + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Beonux Sans Emoji: unexpected content in google/fonts"):
            start("build-script-fonts", "fetch", self.root / "again", root=self.root)

    def test_letters_of_beonux_sans_are_left_out(self):
        """Spaces stay for the shaper, East Asian text keeps wide marks, and Devanagari has a font of its own."""
        for family, kept in (("Beonux Sans Bamum", " \ua6a0"), ("Beonux Sans JP", " \u00b7\u6771"),
                             ("Beonux Sans Extended", " \u1d2c"), ("Beonux Sans Emoji", "A\U0001f5a5")):
            self.assertEqual(set(self.built(family).getBestCmap()), set(map(ord, kept)), family)

    def test_only_the_weight_can_be_chosen(self):
        """The width is settled, the weight keeps its range."""
        for family in ("Beonux Sans Bamum", "Beonux Sans JP"):
            axes = [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in self.built(family)["fvar"].axes]
            self.assertEqual(axes, [("wght", 100, 400, 900)], family)

    def test_letters_are_as_high_as_in_beonux_sans(self):
        """An x of 536 in 1000 becomes one of 1118 in 2048. East Asian characters keep their square."""
        self.assertAlmostEqual(536 / self.built("Beonux Sans Bamum")["head"].unitsPerEm, 1118 / 2048, places=3)
        for family in ("Beonux Sans JP", "Beonux Sans Emoji"):
            self.assertEqual(self.built(family)["head"].unitsPerEm, 1000)

    def test_a_language_font_has_our_name_and_credits_its_source(self):
        """The font is ours by name, and says whose design it is. The mark of Google goes."""
        font = self.built("Beonux Sans Bamum")
        names = font["name"]
        self.assertEqual([names.getDebugName(n) for n in (1, 2, 4, 6, 7, 13)],
                         ["Beonux Sans Bamum", "Regular", "Beonux Sans Bamum", "BeonuxSansBamum-Regular", None,
                          "SIL Open Font License"])
        self.assertTrue(names.getDebugName(0).startswith("Copyright 2022 The Noto Project Authors. Beonux Sans"))
        self.assertEqual(names.getDebugName(10), "Adapted from Noto Sans Small for Beonux Sans.")
        self.assertEqual({record.platformID for record in names.names}, {3})
        self.assertEqual(font["OS/2"].achVendID, "BNUX")
        self.assertEqual(font["OS/2"].ySuperscriptXSize, round(font["head"].unitsPerEm * (5 ** .5 - 1) / 2))

    def test_pictures_stay_as_they_are(self):
        """A font of pictures is only renamed."""
        self.assertEqual(self.built("Beonux Sans Emoji").getTableData("CBDT"), b"pictures")

    def test_other_words_show_the_help(self):
        """A missing folder or an unknown command does nothing."""
        for words in ((), ("build", "one"), ("remove", "one")):
            with self.assertRaisesRegex(SystemExit, "fetch SOURCES"):
                start("build-script-fonts", *words, root=self.root)


if __name__ == "__main__":
    unittest.main()
