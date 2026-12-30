"""Help for the tests that run this repository's programs on a few letters instead of whole fonts."""
import atexit
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
from functools import cache
from pathlib import Path
from unittest import mock

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS, FONTS = ROOT / "scripts", ROOT / "fonts"
sys.path.insert(0, str(SCRIPTS))
ENDINGS = ("", "-italic")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def load(name, called=None, root=ROOT):
    """A script as a module, although a dash in its name keeps Python from importing it."""
    spec = importlib.util.spec_from_file_location(called or name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    module.__file__ = str(root / "scripts" / f"{name}.py")
    spec.loader.exec_module(module)
    return module


def start(name, *arguments, root=ROOT):
    """Run a script from its first line, as if it lay in `root`, and return what it prints.

    The scripts find the fonts from their own place, so a small tree can stand in for this repository.
    """
    said = io.StringIO()
    with mock.patch.object(sys, "argv", [name, *map(str, arguments)]), contextlib.redirect_stdout(said):
        load(name, "__main__", root)
    return said.getvalue()


def small(source, target, text=LETTERS, glyphs=()):
    """Save a copy of a font that has only these characters and glyphs."""
    font = TTFont(source, recalcTimestamp=False)
    subsetter = Subsetter(Options(layout_features=["*"], name_IDs=["*"], notdef_outline=True, glyph_names=True))
    subsetter.populate(text=text, glyphs=glyphs)
    subsetter.subset(font)
    target.parent.mkdir(parents=True, exist_ok=True)
    font.save(target)


def stand_in(folder, name, body):
    """Write a small shell program that takes the place of one that a script starts."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    path.chmod(0o755)


def first_on_path(folder, **more):
    """An environment in which the programs of a folder are found before all others."""
    return mock.patch.dict(os.environ, PATH=os.pathsep.join((str(folder), os.environ["PATH"])), **more)


@cache
def display_tree():
    """A folder with a small Beonux Sans, and the Beonux Display that the build script draws from it."""
    held = tempfile.TemporaryDirectory()
    atexit.register(held.cleanup)
    root = Path(held.name)
    for ending in ENDINGS:
        small(FONTS / f"beonux-sans/beonux-sans{ending}.ttf", root / f"fonts/beonux-sans/beonux-sans{ending}.ttf",
              LETTERS + "éẍẌ ×∞°•■%Хх")
    (root / "fonts/web").mkdir()
    start("build-display-font", root / "fonts/beonux-sans", root / "fonts/beonux-display", "--web", root / "fonts/web")
    return root
