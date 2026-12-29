"""The proof of the installed fonts, with stand-ins for the programs that find and draw them."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from programs import first_on_path, load, stand_in, start

PANGO = """[ "$1" = --version ] && { echo "pango-view 1.57"; exit; }
printf '%s\\n' "$*" >> "${0%/*}/log"
for target; do :; done
echo drawing > "$target"
"""


class TestSystemType(unittest.TestCase):
    """Each test has a system of its own."""

    def setUp(self):
        """A system on which every language finds its Beonux font."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tools, self.output = Path(folder.name) / "bin", Path(folder.name) / "proof"
        self.module = load("proof-system-type")
        stand_in(self.tools, "pango-view", PANGO)
        self.fonts(self.module.FALLBACK)
        system = first_on_path(self.tools, NIRI_SOCKET="", XDG_SESSION_TYPE="wayland")
        system.start()
        self.addCleanup(system.stop)

    def fonts(self, fallback):
        """Write fc-match: the font of a language, or the family that was asked for."""
        cases = "\n".join(f'*:lang={lang}:*) echo "Beonux Sans {name}" ;;' for lang, name in fallback.items())
        stand_in(self.tools, "fc-match", f'case "$3" in\n{cases}\n*) echo "${{3%%:*}}" ;;\nesac')

    def test_the_report_counts_every_sample_and_sheet(self):
        """Every sample in three families, and one sheet for each scale and theme."""
        said = start("proof-system-type", self.output)
        self.assertEqual(said, "108 family/locale checks; 10 raster sheets\n")
        report = json.loads((self.output / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["families"]["Beonux Sans Compact/ja"], "Beonux Sans JP")
        self.assertEqual(report["families"]["Beonux Sans Compact/fr"], "Beonux Sans Compact")
        self.assertEqual((report["session"], report["pango"], report["outputs"]), ("wayland", "pango-view 1.57", []))
        self.assertEqual({p.name for p in self.output.iterdir()}, {*report["rasters"], "report.json"})
        self.assertIn("porcelain-1.25x.png", report["rasters"])
        log = (self.tools / "log").read_text(encoding="utf-8")
        self.assertEqual([log.count(f"--dpi {dots} ") for dots in (96, 120, 144, 192, 288)], [2] * 5)
        self.assertEqual(log.count("--background #10101d "), 5)
        self.assertEqual(log.count('<span lang="bo">'), 10)

    def test_another_font_for_a_language_is_a_failure(self):
        """The message says which language, and what was found."""
        self.fonts({**self.module.FALLBACK, "he": "Arabic"})
        with self.assertRaisesRegex(ValueError, "Beonux Sans, he: expected Beonux Sans Hebrew, got Beonux Sans Arabic"):
            start("proof-system-type", self.output)

    def test_the_screens_of_a_niri_session_are_recorded(self):
        """They are read only where niri runs."""
        stand_in(self.tools, "niri", """[ "$*" = "msg --json outputs" ] && echo '{"eDP-1": {"scale": 2}}'""")
        with mock.patch.dict("os.environ", NIRI_SOCKET="/run/niri.sock"):
            start("proof-system-type", self.output)
        report = json.loads((self.output / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["outputs"], {"eDP-1": {"scale": 2}})


if __name__ == "__main__":
    unittest.main()
