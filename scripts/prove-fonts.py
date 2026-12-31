"""Extract OpenType facts from release binaries and check them in the pinned Lean kernel."""
import argparse
import hashlib
import itertools
import re
import string
import subprocess
import tempfile
from pathlib import Path

from display_facts import ROUND, openings, rounded_corners, source_of
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from serif_facts import line_of, serif_openings

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "fonts"
LANGUAGES = "beonux-sans-languages"
DISPLAY = {"beonux-display.ttf", "beonux-display-italic.ttf"}
SERIF = {"beonux-serif" + cut + slant + ".ttf" for cut in ("", "-display") for slant in ("", "-italic")}
FORMATS = {".otf", ".ttf", ".woff2", ".woff"}


def script_sizes(font, path):
    """The sizes of small raised and lowered figures, which no weight may change."""
    if "MVAR" in font:
        tags = {r.ValueTag for r in font["MVAR"].table.ValueRecord}
        if tags.intersection({"sbxs", "sbys", "spxs", "spys"}):
            raise ValueError(f"{path} varies the certified script size")
    return [getattr(font["OS/2"], "y" + role + axis + "Size")
            for role in ("Subscript", "Superscript") for axis in ("X", "Y")]


def least_letter(font, names):
    """The smallest width, height and advance among these glyphs."""
    glyphs, extents = font.getGlyphSet(), []
    for name in names:
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        x0, y0, x1, y1 = pen.bounds or (0, 0, 0, 0)
        extents.append((int(x1-x0), int(y1-y0), int(glyphs[name].width)))
    return [min(axis) for axis in zip(*extents)]


def statements(path):
    """Read the actual script metrics, variation tags and Latin glyph sizes."""
    with TTFont(path, checkChecksums=2) as font:
        em = font["head"].unitsPerEm
        for value in script_sizes(font, path):
            yield f"nearestGoldenMinor {em} {value}"
        cmap = font.getBestCmap()
        if path.parent.name == LANGUAGES:
            if any(ord(c) in cmap for c in string.ascii_letters):
                raise ValueError(f"{path} would replace letters of Beonux Sans")
            return
        names = [cmap[ord(c)] for c in string.ascii_letters]
        yield f"latinCaseMetrics {len(set(names))} " + " ".join(map(str, least_letter(font, names)))


def tells_steps_apart(wide, high, both, product, area):
    """Whether a corner is large enough to refuse the steps of phi beside the one used. Lean checks the answer."""
    def left(step):
        part = 1 - ((5 ** .5 - 1) / 2) ** step
        return wide * high * (1 + 3 * (part * both + part * part * product) / 1e6) / 20

    return all(abs(area - left(step)) > .3 * (wide + high) + 1e-3 for step in (3, 5))


def display_statements(path):
    """The curves and the openings of Beonux Display, against the Beonux Sans it is drawn from."""
    with TTFont(path) as font, source_of(path) as source:
        for char in ROUND:
            for corner in rounded_corners(font, source, char):
                rule = "goldenCorner" if tells_steps_apart(*corner) else "fullerCorner 4"
                yield f"{rule} " + " ".join(map(str, corner))
        for opening in openings(font):
            yield "goldenOpening " + " ".join(map(str, opening))


def serif_statements(path):
    """The line of Beonux Serif beside that of Beonux Sans, and the openings of the x in titles."""
    with TTFont(path) as font, TTFont(FONTS / "beonux-sans/beonux-sans.ttf") as sans:
        yield "sameLine " + " ".join(map(str, (*line_of(font), *line_of(sans))))
        for opening in serif_openings(font) if "display" in path.name else ():
            yield "goldenOpening " + " ".join(map(str, opening))


def release_files(directories):
    """Every Beonux font in the folders. The core inventory has to be there."""
    required = DISPLAY | SERIF | {"beonux-edition.ttf", "beonux-display-variable.ttf"}
    required.update("beonux-display-" + w + ext for w, ext in itertools.product(
        ("light", "regular", "medium", "semibold", "bold"), (".otf", ".ttf")))
    required.update("beonux-sans" + role + slant + ".ttf" for role, slant in itertools.product(
        ("", "-caption", "-compact"), ("", "-italic")))
    paths = sorted({path for folder in directories for path in folder.rglob("*")
                    if path.name.lower().startswith("beonux") and path.suffix.lower() in FORMATS})
    missing = required - {p.name for p in paths}
    if missing:
        raise ValueError(f"Missing required release files: {sorted(missing)}")
    return paths


def measured(paths):
    """The digest under each name, and what is to be proven of each digest."""
    by_name, checks = {}, {}
    for path in paths:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if by_name.setdefault(path.name, digest) != digest:
            raise ValueError(f"Different bytes for the same release filename: {path}")
        if digest not in checks:
            checks[digest] = sorted({*statements(path), *(display_statements(path) if path.name in DISPLAY else ()),
                                     *(serif_statements(path) if path.name in SERIF else ())})
    return by_name, checks


def lean_text(by_name, checks):
    """The program that Lean checks: one example for each statement."""
    lines = ["import BeonuxFontsProofs.Typography", "open BeonuxFontsProofs.Typography"]
    for filename, digest in sorted(by_name.items()):
        lines.append("-- " + re.sub(r"[^a-zA-Z0-9_.-]", "_", filename) + " " + digest)
        lines.extend("example : " + statement + " = true := by decide" for statement in checks[digest])
    return "\n".join(lines) + "\n"


def prove(directories, certificate=None):
    """Require the core inventory, reject divergent copies and kernel-check the extracted examples."""
    paths = release_files(directories)
    by_name, checks = measured(paths)
    subprocess.run(["lake", "build", "BeonuxFontsProofs.Typography"], cwd=ROOT/"proofs", check=True)
    with tempfile.TemporaryDirectory() as tmp:
        proof = Path(tmp)/"FontMeasurements.lean"
        proof.write_text(lean_text(by_name, checks))
        subprocess.run(["lake", "env", "lean", str(proof)], cwd=ROOT/"proofs", check=True)
        if certificate:
            certificate.write_bytes(proof.read_bytes())
    rules = [statement.split()[0] for facts in checks.values() for statement in facts]
    print(f"Display: {rules.count('goldenCorner')} different corners are at the golden step alone. "
          f"{rules.count('fullerCorner')} small ones cannot tell it from the step beside it.")
    print(f"Lean verified {len(paths)} distributed files, {len(checks)} distinct binaries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extra_font_directories", type=Path, nargs="*")
    parser.add_argument("--certificate", type=Path, help="Retain the kernel-checked Lean source with release-file digests.")
    args = parser.parse_args()
    prove([FONTS, *args.extra_font_directories], args.certificate)
