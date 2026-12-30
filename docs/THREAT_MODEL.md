<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# Threat model (beonux-fonts)

## What is protected

Every program on the desktop reads these fonts. A font that was changed can show a wrong letter, or use a fault in the program that draws it. The credit and the licence of the people who drew the designs are protected too.

What comes from outside counts as wrong until its fingerprint is right. [Figure 1 of the architecture](ARCHITECTURE.md) shows the way.

## Threats

| # | Threat | What stops it | Shown by |
| :--- | :--- | :--- | :--- |
| T1 | A public design is exchanged at its address | Each one is pinned to a commit and a SHA-256, and the build stops when it differs | `fetch` in [build-script-fonts.py](../scripts/build-script-fonts.py), [build-sans-font.py](../scripts/build-sans-font.py), [build-serif-font.py](../scripts/build-serif-font.py); `test_every_design_is_pinned` in [test_sources.py](../tests/test_sources.py) |
| T2 | Somebody puts a changed font into this repository | CI rebuilds the fonts from the sources and compares every byte | `make reproduce` in [ci.yml](../.github/workflows/ci.yml) |
| T3 | A font is added or missing | The folder must hold what the lists say | `test_the_folder_holds_exactly_the_listed_fonts` in [test_sources.py](../tests/test_sources.py), [checksums.py](../scripts/checksums.py) |
| T4 | A letter looks like nothing or like no letter | Every basic Latin letter has its own drawing, with a size and a width | [Typography.lean](../proofs/BeonuxFontsProofs/Typography.lean) |
| T5 | The credit or the licence is lost | Each font names its authors and its licence | `test_every_font_is_a_beonux_font_under_the_open_font_license` and `test_language_fonts_credit_their_source` in [test_fonts.py](../tests/test_fonts.py) |
| T6 | A tool of the build is exchanged | CI installs the font tools by their fingerprints | [requirements-checks.txt](../.github/requirements-checks.txt), [ci.yml](../.github/workflows/ci.yml) |

## What is not stopped

- **The lettering.** `make reproduce` leaves [beonux-lettering](../fonts/beonux-lettering) out, because it has no outside source. Only its fingerprint in `SHA256SUMS` and the review of a change protect it.
- **A bad design at the source.** If a design was already bad at the pinned commit, it is built.
- **Both at once.** Somebody who may change a font may also change its fingerprint and the scripts. Review is the only guard.
- **Letters that look alike.** A Latin and a Cyrillic letter can have the same shape, as in every font. A font cannot warn of a false address.
- **The programs that draw.** A fault in one of them is repaired there.
- **Files after they leave.** The fonts carry no signature of their own. The Beonux image that holds them is signed as a whole.

## Reports

A way to get a changed font past these checks is a vulnerability. [SECURITY.md](../SECURITY.md) says how to report it in private.
