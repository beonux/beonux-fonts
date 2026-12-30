#!/usr/bin/env python3
"""ClusterFuzzLite Atheris fuzz target for the program that measures a font and writes the numbers for Lean.

`prove-fonts.py` takes folders of other people's fonts, and what it reads there ends up in a Lean program.
So a font is either refused, or gives known rules with plain whole numbers and nothing else.
"""

from __future__ import annotations

import contextlib
import importlib
import logging
import re
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import atheris
except ImportError:
    atheris = None

# The fuzzer follows the lines of what it imports here.
with atheris.instrument_imports(include=["fontTools", "prove-fonts"]) if atheris else contextlib.nullcontext():
    from fontTools.ttLib.sfnt import calcChecksum
    prove_fonts = importlib.import_module("prove-fonts")

STATEMENT = re.compile(r"(nearestGoldenMinor( -?[0-9]+){2}|latinCaseMetrics( -?[0-9]+){4})", re.ASCII)


def with_right_sums(data: bytes) -> bytes:
    """The same font with the sums of its tables put right, so that a change gets past the first check."""
    if data[:4] not in (b"\0\1\0\0", b"OTTO", b"true"):
        return data
    font = bytearray(data)
    for entry in range(12, 12 + 16 * int.from_bytes(data[4:6], "big"), 16):
        if entry + 16 > len(data):
            break
        name, _, start, length = struct.unpack_from(">4sLLL", data, entry)
        table = data[start:start + length]
        if name == b"head":
            table = table[:8] + bytes(4) + table[12:]
        struct.pack_into(">L", font, entry + 4, calcChecksum(table))
    return bytes(font)


def measured(data: bytes, folder: str) -> list[str] | None:
    """What the program says of a font in a folder of this name, or nothing if it refuses the font."""
    with tempfile.TemporaryDirectory() as tree:
        path = Path(tree) / folder / "beonux-given.ttf"
        path.parent.mkdir()
        path.write_bytes(data)
        logging.disable()
        try:
            return list(prove_fonts.statements(path))
        # fontTools has no single error for a broken font, and each of them ends the program.
        except Exception:
            return None
        finally:
            logging.disable(logging.NOTSET)


def check(data: bytes) -> None:
    """Property checked on any bytes: nothing but known rules with whole numbers reaches Lean."""
    data = with_right_sums(data)
    for folder in ("given", prove_fonts.LANGUAGES):
        for statement in measured(data, folder) or ():
            assert STATEMENT.fullmatch(statement), statement


def main() -> None:
    """Run the Atheris loop under ClusterFuzzLite."""
    if atheris is None:
        return
    atheris.Setup(sys.argv, check)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
