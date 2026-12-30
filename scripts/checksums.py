"""Write fonts/SHA256SUMS, or check it with --check."""
import sys
from hashlib import sha256
from pathlib import Path

FONTS = Path(__file__).resolve().parents[1] / "fonts"
RECORD = FONTS / "SHA256SUMS"
FORMATS = {".otf", ".ttf", ".woff2"}

files = sorted(p for p in FONTS.rglob("*") if p.suffix in FORMATS)
text = "".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(FONTS).as_posix()}\n" for p in files)
if sys.argv[1:] != ["--check"]:
    RECORD.write_text(text, encoding="utf-8")
elif RECORD.read_text(encoding="utf-8") != text:
    raise SystemExit("fonts/SHA256SUMS does not match the fonts. Run make fonts.")
print(f"{len(files)} fonts recorded.")
