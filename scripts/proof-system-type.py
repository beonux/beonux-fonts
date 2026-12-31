"""Proof the installed Beonux type stack using native fontconfig and Pango/Cairo."""
import argparse
import json
import os
import shutil
import subprocess
from itertools import product
from pathlib import Path

SAMPLES = {
    "en": "Beonux Sans", "fr": "Écran", "de": "Größe", "es": "Conexión", "it": "Perché",
    "nl": "Weergave", "pt": "Opções", "eo": "Ŝanĝi", "hu": "Betű", "sv": "Skärm",
    "id": "Berkas", "pl": "Źródło", "tr": "Iğdır", "vi": "Nguyễn", "el": "Ρυθμίσεις",
    "uk": "Їжак", "bg": "Екран", "ru": "Экран", "ar": "شاشة", "fa": "پژوهش",
    "he": "מסך", "hi": "फ़ाइल", "ka": "ეკრანი", "ja": "東京", "ko": "한글",
    "zh-cn": "汉字", "zh-tw": "漢字", "und": "🖥", "th": "หน้าจอ", "ta": "திரை",
    "bn": "পর্দা", "hy": "Էկրան", "am": "ማያ", "km": "អេក្រង់", "my": "မျက်နှာပြင်", "bo": "བརྙན་ཤེལ",
}
FALLBACK = {"ar": "Arabic", "fa": "Arabic", "he": "Hebrew", "hi": "Devanagari",
            "ka": "Georgian", "ja": "JP", "ko": "KR", "zh-cn": "SC",
            "zh-tw": "TC", "und": "Emoji", "th": "Thai", "ta": "Tamil", "bn": "Bengali",
            "hy": "Armenian", "am": "Ethiopic", "km": "Khmer", "my": "Myanmar", "bo": "Tibetan"}


def output(*command):
    """Return UTF-8 command output and propagate a missing tool or failed renderer."""
    return subprocess.check_output(command, text=True).strip()


FAMILIES = ("Beonux Sans", "Beonux Sans Caption", "Beonux Sans Compact")
SIZES = [(10, "Beonux Sans Caption"), (12, "Beonux Sans Caption"), (14, "Beonux Sans Compact"),
         (17, "Beonux Sans"), (40, "Beonux Sans")]
THEMES = [("dusk", "#f1f0f8", "#10101d"), ("porcelain", "#191721", "#f2ece3")]


def resolved_family(family, lang):
    """The font that the system takes for a language. It has to be ours."""
    chars = " ".join(f"{ord(c):x}" for c in sorted(set(SAMPLES[lang])) if c != " ")
    resolved = output("fc-match", "-f", "%{family[0]}", f"{family}:lang={lang}:charset={chars}")
    wanted = f"Beonux Sans {FALLBACK[lang]}" if lang in FALLBACK else family
    if resolved != wanted:
        raise ValueError(f"{family}, {lang}: expected {wanted}, got {resolved}")
    return resolved


def sample_text():
    """Every size, then every language."""
    return "\n".join([
        *(f'<span font_family="{family}" size="{round(size * .75 * 1024)}">'
          f'BEONUX  Beonux  beonux   XENON  Xenon  xenon   Ẋẋ  Ẍẍ  ×   12:08 · 86%</span>' for size, family in SIZES),
        *(f'<span lang="{lang}">Beonux · {sample}</span>' for lang, sample in SAMPLES.items())])


def proof(directory):
    """Check resolved families and write actual raster samples at five device scales."""
    directory.mkdir(parents=True, exist_ok=True)
    report = {"session": os.getenv("XDG_SESSION_TYPE", "offscreen"), "outputs": [],
              "pango": output("pango-view", "--version"), "families": {}, "rasters": []}
    if os.getenv("NIRI_SOCKET") and shutil.which("niri"):
        report["outputs"] = json.loads(output("niri", "msg", "--json", "outputs"))
    for family, lang in product(FAMILIES, SAMPLES):
        report["families"][family + "/" + lang] = resolved_family(family, lang)
    for scale, (theme, ink, paper) in product((1, 1.25, 1.5, 2, 3), THEMES):
        target = directory / f"{theme}-{scale}x.png"
        output("pango-view", "--no-display", "--backend=cairo", "--markup", "--hinting=slight",
               "--dpi", str(int(96 * scale)), "--font", "Beonux Sans 11", "--margin", "12",
               "--foreground", ink, "--background", paper, "--text", sample_text(), "--output", str(target))
        report["rasters"].append(target.name)
    (directory / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(report['families'])} family/locale checks; {len(report['rasters'])} raster sheets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    proof(parser.parse_args().output_directory)
