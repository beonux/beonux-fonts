# Beonux typography

Beonux Sans is the system face. Its upright and italic cuts use the optical-size and weight masters from Inter 4.1, with a tailed lowercase l and a spurred capital G selected for Beonux. The optical size changes from 14 to 32 points. The X and x are whole, because the cut belongs to titles. Both cuts support weights from 100 to 900.

Beonux Display is the face for titles. It has nine weights, from Ultralight to Black, each with an italic, and the characters and widths of Beonux Sans at its largest optical size. Its curves are fuller and its Latin X and x have four separate arms. Use it from 29 px on.

Beonux Edition carries the geometric brand lettering. Use the supplied vector wordmark for the logo. A product name within a sentence follows the type of the sentence. The system installs Edition for the brand inscription.

| Role | Family | Size / line height | Weight |
| --- | --- | --- | --- |
| Website title | Beonux Sans | 40 / 44 px on desktop, 32 / 36 px on phones | 600 |
| Large title on the desktop | Beonux Display | 29 px and above | 600–700 |
| Reading text | Beonux Sans | 17 / 28 px on desktop, 16 / 26 px on phones | 400 |
| Navigation and controls | Beonux Sans | 15 / 20 px on the website, theme sizes on the desktop | 500–550 |
| Clock, time zone and small hints | Beonux Sans Caption | Theme small size | 400–600 |
| Settings navigation | Beonux Sans Compact | Theme label size, with wrapping | 500 |
| Brand inscription | Beonux Edition | 28 px and above | 600–700 |
| Code and terminal | Beonux Sans Mono | User preference | 400 |

Enable automatic optical sizing on the web. Keep tracking neutral for reading and labels, and set headline tracking to −0.02 em. Use tabular figures for changing numeric values. Preserve the user's choice of desktop font and keep system fallbacks for other scripts.

## Build Beonux Sans

`make fonts` rebuilds every font in this repository and `make reproduce` compares a rebuild with the files here, byte for byte. Both download the [Inter 4.1 masters](https://github.com/rsms/inter/tree/v4.1/docs/font-files) and the Noto designs into `build/sources` the first time and check their SHA-256 digests. [build-all.sh](../scripts/build-all.sh) shows each step.

Distribute upright and italic for Sans, Caption and Compact as TrueType for the desktop and WOFF2 for the website, wiki and press site. Caption and Compact keep weight variation from 100 to 900 and use the 14-point optical master. Caption adds spacing around letters. Compact adjusts sidebearings and the interior spans of M, W, m and w. The static cuts are for press documents. They use the text optical master for paragraphs and the display master for covers. Include the [Beonux Sans OFL notice](../fonts/beonux-sans/OFL.txt). Proof UI copy such as “Intel”, “Illustration” and “12:08”, and French text such as “À l’œuvre”, in Dusk and Porcelain.

## Build Beonux Display

[build-display-font.py](../scripts/build-display-font.py) draws Beonux Display from Beonux Sans, so from Inter 4.1, at an optical size of 32. No other font was opened, measured or traced for it, and it needs only fontTools.

- **Curves.** Each round corner becomes one cubic curve with the area of the original, and its two handles then come closer to the corner by the part 1/φ⁴ of what they left free. True circles, such as dots and the ring of ©, stay circles.
- **The x.** Each arm is cut square across its stroke. The arms stand apart by the stroke divided by φ³. In the heaviest weight it is φ⁵, because at φ³ the arms would shrink to dots. The opening is never less than 26 units, or it would close on a screen, so the lightest weights are wider open than the golden ratio asks.
- **What stays.** All widths, the space around the letters, the kerning and the heights, and every Greek and Cyrillic letter and mathematical sign that looks like an x.

## Build Beonux Sans Mono

Beonux Sans Mono is the fixed-width cut for terminals and code, in six weights with italics: Light, Regular, Medium, Semibold, Bold and Heavy. Every character fills one 1229-unit cell. A letter takes its heights from the wanted weight and its widths from a heavier or lighter one, so narrowed stems keep their thickness. Slabs carry i, j, l and I across the cell, and zero is slashed. Lines and blocks from U+2500 to U+259F are drawn to join between cells.

```sh
uv run --no-project --with fonttools==4.69.1 --with brotli==1.2.1 python scripts/build-mono-font.py fonts/beonux-sans /tmp/beonux-sans-mono
```

## What the golden ratio governs

The recommended synthetic superscript and subscript squares in every Beonux font use one em divided by φ, rounded to the nearest font unit. This gives 618 units on the 1000-unit grid of the brand lettering, and 1266 on the 2048-unit grid of Sans and Display. Native superscript glyphs and application-specific layout have their own positioning.

The original Beonux Edition brand lettering retains its own crossing.

In Beonux Display, Lean checks the curves of every Latin letter in the three drawn weights, upright and italic, against the step 1/φ⁴, and the openings of X and x with the exceptions above. Both are measured in the finished files. The curves are held to 3/10 of a unit along the two sides of each corner. Lean also refuses the steps 1/φ³ and 1/φ⁵, except on a few small corners, where the grid of the font is too coarse to tell them apart. `make prove` prints how many.

Reading text is not golden. Beonux Sans keeps the heights, the line height, every width and all kerning of Inter 4.1, so a line set in Inter breaks at the same words. `make reproduce` compares them with Inter. [Coming from another font](USER-MANUAL.md#coming-from-another-font) has the steps.

The l with a tail and the G with a spur are drawn within the widths of the plain letters. For the G nothing is lost, because only its empty space was wider. The l loses the difference at two places, shared by the golden ratio: its tail gets shorter by the larger part, 1/φ, and the space in front of the stem by the smaller one, 1/φ². The room behind the tail stays. The features `cv05`, `cv10` and `ss02` still give the wide drawings, as in Inter. In Beonux Sans Mono every letter has a whole cell, so its l keeps the long tail.

### Reproduce the checks

From the repository root, put the Lean toolchain in `proofs/lean-toolchain`, HarfBuzz utilities and Python with fontTools and Brotli on your path.

```sh
make prove
python3 scripts/verify-sans-font.py build/sources/inter fonts/beonux-sans
python3 scripts/proof-system-type.py /tmp/beonux-type-proof
```

The first command extracts script sizes, and the basic Latin upper- and lowercase glyph measurements from the packaged fonts. Lean proves that the nearest golden minor is unique and checks the extracted values with integer arithmetic. The extractor rejects variable script-size overrides. It accepts additional font directories to cover the shell, websites and print deliveries and rejects different files under the same release filename. The fontTools decoder and the extractor form the boundary between the font bytes and the Lean statements.

The second command shapes “BEONUX”, “Beonux” and “beonux”, accented X and x, and the Croatian capital, titlecase and lowercase digraphs. It checks precomposed and decomposed accents, tabular clock widths and independent Greek, Cyrillic and mathematical signs. The [compact-label fixture](typography-labels.tsv) uses English, German and French settings messages. It measures every label at 14 px, weight 500 and a 144 px text budget. Keep long labels free to wrap, including after users enlarge text.

### Languages and displays

Beonux Sans draws Latin, Greek and Cyrillic. Every other writing system has its own font in the family, such as Beonux Sans Arabic, Beonux Sans JP and Beonux Sans Emoji, so the main font stays small. There are 170 of them, about 97 MB, in [their own folder](../fonts/beonux-sans-languages). Each is adapted from the open-licensed Noto design named in its description record. [The list](../scripts/script-fonts.tsv) pins every source by address and SHA-256.

The builder leaves out what Beonux Sans already draws, matches the size to its x-height, keeps the weight axis and renames the font with its authors and licence. East Asian characters keep their full square. Tibetan and a few historic scripts come from Noto Serif, because Noto has no sans design for them.

The Linux proof uses fontconfig and Pango/Cairo to match 36 language or symbol samples in all three Sans families and render Dusk and Porcelain at 1×, 1.25×, 1.5×, 2× and 3×. Run it in a Niri session to record the attached outputs alongside the rasters.

For physical acceptance, compare the clock, accented labels and the launcher on a 1080p panel at 100%, the Intel MacBook Air Retina panel at its usual scale, and a 4K panel at 150% and 200%. Drag Settings between displays, enlarge text to 150% and 200%, switch theme and inspect the cut, diacritics, wrap and focus at normal viewing distance. Record panel model, output scale, text scale and any clipping. This pass requires real displays.

## Beonux Serif

Beonux Serif is for long reading, such as an article or a book. Beonux Serif Display is for titles from 29 px. Both have eight weights, from Thin to Black, and a drawn italic. The size axis changes the drawing by itself: small text is sturdier, and large text is finer.

Capitals are 1490 units high on a grid of 2048 and a line is 2478, the same as in Beonux Sans, so both can stand on one line. The small letters are 1094 high at 14 px, against 1118 in Beonux Sans.

The X and x of titles have four arms, as in Beonux Display. The arms stand apart by the heavy stroke divided by φ³, or φ⁵ in the heaviest weight, and never by less than 26 units. Text keeps a whole x. Greek chi and the Cyrillic letter keep it in titles too.

The outlines come from [Source Serif 4.005](https://github.com/adobe-fonts/source-serif/tree/2823e993c53fca27c5c8749f529b56a5a7c77b6b) by Adobe, under the SIL Open Font License. “Source” is a reserved name, so it appears only in the notices. [The builder](../scripts/build-serif-font.py) checks the digest of both source files.

It covers Latin with Vietnamese, modern Greek and Cyrillic. Ancient Greek accents and all other scripts come from Beonux Sans and its language fonts.

## Build Beonux Edition

The master is the original [lettering as a variable font](../fonts/beonux-lettering/beonux-display-variable.ttf). The [Edition drawing and build source](../scripts/build-edition-font.py) defines new glyphs, their positions, the weight masters and optical kerning.

From the root of this repository, run the following command with uv installed.

```sh
uv run --no-project --with fonttools==4.69.1 --with brotli==1.2.1 python scripts/build-edition-font.py /tmp/beonux-edition
```

Review “AVANT”, “Qu’est-ce qui change ?”, “Un cœur à l’œuvre” and “ÉÈÊËÇ Œ œ À” at phone and desktop sizes in Dusk and Porcelain.

The underlying lettering, its wordmark and the original headline scale are documented in the [Beonux Design Guidelines 0.0.4](https://cloudcdn.pro/beonux-icons/v1/documents/beonux-design-guidelines-0.0.4.pdf).
