"""How much room each family takes, and how long a program needs to open one font and draw its first letter.

    python scripts/bench.py [FOLDER]

One line for each family in `fonts/`, or in FOLDER. Reading is done by fontTools, which is slower than
the library that draws on a screen, so compare one line with another, or with an earlier day.
"""
import statistics
import sys
import time
from pathlib import Path

from fontTools.pens.basePen import NullPen
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parents[1] / "fonts"


def draw(path):
    """Open the font and draw the first letter it has; emoji are pictures and have no lines to draw. The milliseconds that took."""
    start = time.perf_counter()
    with TTFont(path) as font:
        letters = font.getBestCmap()
        if {"glyf", "CFF ", "CFF2"} & set(font.keys()):
            font.getGlyphSet()[letters[min(letters)]].draw(NullPen())
    return (time.perf_counter() - start) * 1000


def family(folder):
    """The line about one family."""
    files = sorted(path for path in folder.iterdir() if path.suffix in {".ttf", ".otf", ".woff2"})
    if not files:
        return None
    size = sum(path.stat().st_size for path in files) / 1e6
    times = [draw(path) for path in files]
    return f"  {folder.name:<24}{len(files):4} fonts {size:7.2f} MB   median {statistics.median(times):6.1f} ms   slowest {max(times):7.1f} ms"


def main(folder=FONTS):
    """Every family."""
    print("\n".join(filter(None, (family(each) for each in sorted(Path(folder).iterdir()) if each.is_dir()))))


if __name__ == "__main__":
    main(*sys.argv[1:])
