"""Build Beonux Serif and Beonux Serif Display from the OFL-licensed Source Serif 4 masters."""
import argparse
from hashlib import sha256
from pathlib import Path

from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont
from serif_outlines import cut_x, keep_whole
from type_proportions import script_metrics

# Release 4.005 of https://github.com/adobe-fonts/source-serif, commit 2823e993c53fca27c5c8749f529b56a5a7c77b6b.
SOURCES = {
    False: ("SourceSerif4Variable-Roman.ttf", "14d360ee1b76655da9276628b229e11671bc1f5d1083636144db6677d452cf55"),
    True: ("SourceSerif4Variable-Italic.ttf", "6a059a64838978d54e8fab71ed86b0d82e948c0e12b2664d0c15166326dcff82"),
}
EM = 2048
GROWN = 2224  # 1000 units become 2224 of 2048, so that capitals are 1490 high as in Beonux Sans
ASCENT, DESCENT = 1984, -494  # the line of Beonux Sans, so that a change of font moves no line
WEIGHTS = ("Thin", "Light", "Regular", "Medium", "Semibold", "Bold", "Heavy", "Black")
CUTS = {"Beonux Serif": (8, 14, 60), "Beonux Serif Display": (29, 32, 60)}


def same_size(font):
    """Give the letters the capitals and the line height of Beonux Sans."""
    scale_upem(font, GROWN)
    font["head"].unitsPerEm = EM
    metrics, line = font["OS/2"], font["hhea"]
    metrics.sTypoAscender = line.ascent = ASCENT
    metrics.sTypoDescender = line.descent = DESCENT
    metrics.sTypoLineGap = line.lineGap = 0
    metrics.usWinAscent, metrics.usWinDescent = font["head"].yMax, -font["head"].yMin
    metrics.fsSelection |= 1 << 7
    table = font["MVAR"].table  # a line keeps its height in every weight
    table.ValueRecord = [r for r in table.ValueRecord if r.ValueTag not in {"hasc", "hdsc", "hlgp", "hcla", "hcld"}]
    table.ValueRecordCount = len(table.ValueRecord)


def set_names(font, family, italic):
    """Name the family. The authors, their trade mark notice and the licence stay."""
    style = "Italic" if italic else "Regular"
    short = family.replace(" ", "")
    labels = {1: family, 2: style, 3: f"{short}-{style}-0.0.1", 4: family + (" Italic" if italic else ""),
              5: "Version 0.0.1",
              6: f"{short}-{style}", 10: "Adapted from Source Serif 4 for Beonux.", 16: family, 17: style, 25: short + ("Italic" if italic else "")}
    table = font["name"]
    table.names = [r for r in table.names if r.nameID in {0, 7, 8, 9, 11, 13, 14} or r.nameID >= 256]
    for number, text in labels.items():
        table.setName(text, number, 3, 1, 0x409)
    font["OS/2"].achVendID = "BNUX"
    font["head"].fontRevision = .001


def style_name(weight, italic):
    """How apps list a weight."""
    if weight == "Regular":
        return "Italic" if italic else "Regular"
    return weight + " Italic" * italic


def weight_value(step, weight):
    """One weight in the table of axes. Regular says which weight is its bold."""
    return {"value": step * 100, "name": weight, **({"flags": 2, "linkedValue": 700} if step == 4 else {})}


def name_weights(font, italic):
    """Give each weight its name, so that every app can list them, and describe the axes."""
    names, instances = font["name"], []
    low, start, high = next((a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes if a.axisTag == "opsz")
    short = names.getDebugName(25)
    for step, weight in enumerate(WEIGHTS, 2):
        style = style_name(weight, italic)
        one = NamedInstance()
        one.coordinates = {"wght": step * 100, "opsz": start}
        one.subfamilyNameID = names.addMultilingualName({"en": style}, font, mac=False)
        one.postscriptNameID = names.addName(f"{short}-{style.replace(' ', '')}", platforms=((3, 1, 0x409),))
        instances.append(one)
    font["fvar"].instances = instances
    names.removeUnusedNames(font)  # the old styles, whose names hold the reserved word
    weights = [weight_value(step, weight) for step, weight in enumerate(WEIGHTS, 2)]
    sizes = [{"value": v, "name": f"{v:g} pt", **({"flags": 2} if v == start else {})} for v in (low, start, high)]
    slope = {"value": 1, "name": "Italic"} if italic else {"value": 0, "name": "Roman", "flags": 2, "linkedValue": 1}
    buildStatTable(font, [{"tag": "opsz", "name": "Optical size", "ordering": 0, "values": sizes},
                          {"tag": "wght", "name": "Weight", "ordering": 1, "values": weights},
                          {"tag": "ital", "name": "Italic", "ordering": 2, "values": [slope]}], macNames=False)


def flush_left(font):
    """Write the true left edge of every letter. Rounding moved some by a unit, and FreeType would move the letter."""
    letters = font["glyf"]
    for name, (width, _) in list(font["hmtx"].metrics.items()):
        letters[name].recalcBounds(letters)
        font["hmtx"][name] = width, getattr(letters[name], "xMin", 0)


def smooth(font):
    """Ask for smooth edges at every size. The letters carry no instructions for a coarse grid."""
    table = font["gasp"] = newTable("gasp")
    table.version, table.gaspRange = 1, {0xFFFF: 0x000A}


def build(masters, output, web=None):
    """Build both families, upright and italic, and copies for websites if a folder for them is given."""
    output.mkdir(parents=True, exist_ok=True)
    for italic, (filename, digest) in SOURCES.items():
        source = masters / filename
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Expected the pinned Source Serif 4.005 master: {source}")
        for family, sizes in CUTS.items():
            font = TTFont(source, recalcTimestamp=False)
            font = instantiateVariableFont(font, {"opsz": sizes}, overlap=OverlapMode.KEEP_AND_SET_FLAGS)
            same_size(font)
            script_metrics(font)
            if family.endswith("Display"):
                keep_whole(font)
                cut_x(font, italic)
            set_names(font, family, italic)
            name_weights(font, italic)
            flush_left(font)
            smooth(font)
            stem = family.lower().replace(" ", "-") + ("-italic" if italic else "")
            font.save(output / f"{stem}.ttf")
            if web:
                web.mkdir(parents=True, exist_ok=True)
                font.flavor = "woff2"
                font.save(web / f"{stem}.woff2")


def main():
    """Read the folders from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("masters", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--web", type=Path, help="a folder for the WOFF2 files")
    args = parser.parse_args()
    build(args.masters, args.output, args.web)


if __name__ == "__main__":
    main()
