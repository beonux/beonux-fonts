<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# Architecture (beonux-fonts)

The fonts in this repository are built by scripts from public designs. Nobody edits a font file by hand. A rebuild gives the same files byte for byte, and CI checks that.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 48, "rankSpacing": 76}}}%%
flowchart TB
    SRC["<b>Public designs</b><br/>Inter, Noto, Source Serif 4"]:::ingress
    PIN["<b>Pin</b><br/>Commit and SHA-256"]:::security
    BUILD["<b>Build scripts</b><br/>scripts/build-*.py"]:::control
    FONTS["<b>Fonts</b><br/>fonts/ and SHA256SUMS"]:::storage
    CHECK["<b>Checks</b><br/>Tests, Lean and a rebuild"]:::security
    SRC --> PIN
    PIN -->|"only the expected file"| BUILD
    BUILD --> FONTS
    FONTS --> CHECK
    classDef ingress fill:#E8F0FE,stroke:#1D4ED8,stroke-width:2px,color:#0F172A
    classDef control fill:#FEF3E2,stroke:#9A4A00,stroke-width:2px,color:#0F172A
    classDef security fill:#E7F6EC,stroke:#166534,stroke-width:2px,color:#0F172A
    classDef storage fill:#EEF2F6,stroke:#334155,stroke-width:2px,color:#0F172A
```

Figure 1. The way from a public design to a Beonux font. A design that differs from its fingerprint stops the build.

**Legend:** blue is what comes from outside, green is a check, amber builds, grey is what is kept. An arrow shows the order.

**Terms & units:** SHA-256: a fingerprint of 256 bits. Lean 4: a language in which a proof is checked by a program. CI: the checks that GitHub runs. WOFF2: a packed font for websites. OFL: the SIL Open Font License. Unit: the smallest step on the grid of a font.

## The data

- **Sources**: each design has an address with a commit, and a SHA-256. Those from Noto stand in [script-fonts.tsv](../scripts/script-fonts.tsv), the others in the script that uses them.
- **Fonts** ([fonts](../fonts)): one folder for each family, with its licence beside it. [SHA256SUMS](../fonts/SHA256SUMS) lists every font.
- **Facts**: `make prove` measures the finished fonts and writes the numbers as Lean statements. They are not kept.

The lettering in [beonux-lettering](../fonts/beonux-lettering) is original artwork. It has no source outside this repository, so it cannot be rebuilt.

## The scripts

| Script | What it makes |
| :--- | :--- |
| [build-all.sh](../scripts/build-all.sh) | Everything, in order |
| [build-sans-font.py](../scripts/build-sans-font.py) | Beonux Sans, from Inter |
| [build-display-font.py](../scripts/build-display-font.py) and [build-mono-font.py](../scripts/build-mono-font.py) | Display and Mono, from Beonux Sans |
| [build-serif-font.py](../scripts/build-serif-font.py) | Beonux Serif, from Source Serif 4 |
| [build-script-fonts.py](../scripts/build-script-fonts.py) | The fonts for other languages, from Noto |
| [build-edition-font.py](../scripts/build-edition-font.py) | Beonux Edition, from the lettering |

[Beonux typography](TYPOGRAPHY.md) says how each design was changed and why.

## What checks it

| Check | What it covers | Where |
| :--- | :--- | :--- |
| `make reproduce` | A rebuild from the public sources equals `fonts/` byte for byte, but for the lettering, and every width and all kerning of Beonux Sans are those of Inter | [ci.yml](../.github/workflows/ci.yml) |
| `make test` | Names, credits, licences, widths and characters of the fonts | [tests](../tests) |
| `make prove` | Measurements of the finished fonts, such as the curves of Beonux Display | [prove-fonts.py](../scripts/prove-fonts.py), [Typography.lean](../proofs/BeonuxFontsProofs/Typography.lean) |

Lean checks the numbers. That the numbers are those of the font rests on [prove-fonts.py](../scripts/prove-fonts.py) and fontTools.

Other repositories take their fonts from here. `make install` puts six families and their licences into a system tree ([Makefile](../Makefile)).
