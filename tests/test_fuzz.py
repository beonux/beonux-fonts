"""The fuzz target on fonts of this repository, whole and broken, without the fuzzer."""
import random
import sys
import unittest
from unittest import mock

from programs import FONTS, ROOT

sys.path.insert(0, str(ROOT / "fuzz"))
import fuzz_measured_font as target

LANGUAGE = FONTS / "beonux-sans-languages/BeonuxSansLydian.ttf"
LETTERS = FONTS / "beonux-lettering/beonux-display-regular.ttf"


class TestFuzz(unittest.TestCase):
    """What the fuzzer relies on holds."""

    def test_a_good_font_gives_statements(self):
        """Without this the target could refuse everything and never find a thing."""
        self.assertEqual(len(target.measured(LETTERS.read_bytes(), "given")), 5)
        self.assertEqual(len(target.measured(LANGUAGE.read_bytes(), target.prove_fonts.LANGUAGES)), 4)

    def test_a_changed_font_gets_past_the_sums(self):
        """A change of one number is refused as it is, and is read once the sums are right."""
        data = bytearray(LANGUAGE.read_bytes())
        entry = data.index(b"OS/2", 12)
        start = int.from_bytes(data[entry + 8:entry + 12], "big")
        data[start + 11] ^= 1
        folder = target.prove_fonts.LANGUAGES
        self.assertIsNone(target.measured(bytes(data), folder))
        self.assertEqual(len(target.measured(target.with_right_sums(bytes(data)), folder)), 4)

    def test_broken_fonts_say_nothing_else(self):
        """A few hundred broken fonts, the same ones each time."""
        chance, font = random.Random(5), LANGUAGE.read_bytes()
        for data in (b"", b"\0\1\0\0\xff\xff", font[:200], font):
            target.check(data)
        for _ in range(300):
            data = bytearray(font)
            for _ in range(chance.randint(1, 4)):
                data[chance.randrange(len(data))] = chance.randrange(256)
            target.check(bytes(data))

    def test_every_seed_is_refused_or_gives_plain_numbers(self):
        """The fuzzer begins with these fonts: one fault in each."""
        seeds = sorted((ROOT / "fuzz/corpus/measured_font").glob("*.ttf"))
        self.assertEqual(len(seeds), 5)
        read = {seed.stem for seed in seeds
                if target.measured(target.with_right_sums(seed.read_bytes()), target.prove_fonts.LANGUAGES)}
        self.assertEqual(read, {"huge-subscript", "no-units"})
        for seed in seeds:
            target.check(seed.read_bytes())

    def test_text_in_the_place_of_a_number_is_found(self):
        """The target sees the fault that it is there for."""
        with mock.patch.object(target.prove_fonts, "statements", return_value=["nearestGoldenMinor 1 2 = true := x"]):
            self.assertRaises(AssertionError, target.check, b"")


if __name__ == "__main__":
    unittest.main()
