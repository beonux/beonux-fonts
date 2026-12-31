"""Check Beonux's case drawings, interpolation and shaping against the pinned masters."""
import argparse
import csv
import json
import subprocess
import unicodedata
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont


def shape(path, text, axes, features="kern"):
    """Shape real text with the requested user coordinates, ignoring source cluster numbering."""
    return json.loads(subprocess.check_output(["hb-shape", str(path), text, "--no-clusters",
                      "--output-format=json", "--variations=" + axes, "--features=" + features], text=True))


WORDS = ("BEONUX", "Beonux", "beonux", "XENON", "Xenon", "xenon", "LINUX", "Linux", "linux",
         "ẊÉNON", "Ẋénon", "ẋénon", "Ẍ", "ẍ", "Ǆ", "ǅ", "ǆ", "Ǉǈǉ", "Ǌǋǌ", "Ǳǲǳ",
         "AXA", "Xe", "xylophone", "IJsselmeer", "İstanbul")


def check_words(path, axes):
    """Each word looks the same with whole and with composed accents, and lacks no letter."""
    for word in WORDS:
        normal = shape(path, word, axes)
        assert normal == shape(path, unicodedata.normalize("NFD", word), axes), (path, axes, word)
        assert all(g["g"] != ".notdef" for g in normal)


def check_figures(path, axes):
    """Figures of one width make times of one width."""
    widths = {sum(g["ax"] for g in shape(path, s, axes, "tnum")) for s in ("11:11", "20:08", "88:88")}
    assert len(widths) == 1, (path, axes, widths)


def drawn(glyphs, name):
    """The steps that draw a glyph."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    return pen.value


def check_x(built, source, names):
    """The x is whole in reading text, in every script. Only Beonux Display cuts it."""
    for char in "XxΧХх×":
        ours, theirs = drawn(built, names[ord(char)]), drawn(source, names[ord(char)])
        assert len(ours) == len(theirs)
        for (step, points), (other, expected) in zip(ours, theirs):
            assert step == other and len(points) == len(expected)
            moved = [abs(i - j) for one, two in zip(points, expected) for i, j in zip(one, two)]
            assert max(moved, default=0) <= 1.1, (char, step)


def check_face(path, source, role):
    """One file at each extreme of weight and size. Returns how many there were."""
    font = TTFont(path)
    names = font.getBestCmap()
    assert names[ord("×")] == "multiply"
    places = [(weight, size) for weight in (100, 400, 600, 900) for size in ((14,) if role else (14, 23, 32))]
    for weight, size in places:
        axes = f"wght={weight},opsz={size}"
        check_words(path, axes)
        check_figures(path, axes)
        built = font.getGlyphSet(location={"wght": weight, **({} if role else {"opsz": size})})
        check_x(built, source.getGlyphSet(location={"wght": weight, "opsz": size}), names)
    return len(places)


def check_labels(standard, compact):
    """Every label is narrower in the compact cut. Prints how many fit into one line."""
    units = TTFont(standard)["head"].unitsPerEm
    fits = [0, 0]
    labels = Path(__file__).resolve().parents[1] / "docs/typography-labels.tsv"
    with labels.open() as source:
        for row in csv.DictReader(source, delimiter="\t"):
            widths = [sum(g["ax"] for g in shape(face, row["label"], "wght=500,opsz=14"))
                      * 14 / units for face in (standard, compact)]
            assert widths[1] < widths[0], (row, widths)
            for index, width in enumerate(widths):
                fits[index] += width <= 144
            print(f"{row['locale']} {row['label']}: {widths[0]:.1f} → {widths[1]:.1f} px")
    print(f"Single-line fit at 144 px: Sans {fits[0]}, Compact {fits[1]}")


def verify(masters, built):
    """Test both cases and accents at all weight extremes and optical endpoints."""
    checks = 0
    for slope in ("", "-italic"):
        source = TTFont(masters / ("InterVariable-Italic.woff2" if slope else "InterVariable.woff2"))
        for role in ("", "-caption", "-compact"):
            checks += check_face(built / f"beonux-sans{role}{slope}.ttf", source, role)
    print(f"{checks} style, weight and optical-size combinations passed")
    check_labels(built / "beonux-sans.ttf", built / "beonux-sans-compact.ttf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("masters", type=Path)
    parser.add_argument("built", type=Path)
    args = parser.parse_args()
    verify(args.masters, args.built)
