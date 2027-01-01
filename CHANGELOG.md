# Changelog

All notable changes to this project will be documented in this file.

## [0.0.1] - Unreleased

### Highlights

* **Your lines stay as they are**: text set in Inter breaks at the same words in Beonux Sans, and a check compares every width.
* **One family for many scripts**: 170 fonts for other languages, symbols and emoji stand beside Beonux Sans, a cut for the terminal, a serif and a face for titles.
* **Built from public sources**: a check builds the fonts again from the originals and compares them byte for byte. Only the brand lettering is drawn by us alone.
* **Free to use and to put into documents**: the fonts are under the SIL Open Font License.

### Changes

- A release has its list of files as CycloneDX too, beside SPDX.
- No function is over a limit of the standard any more.
- The l and the G have the width they have in Inter, and CI compares every width and all kerning with the original.
- Small corners in Beonux Display, such as the tail of the l, are closer to the curve that Lean checks.
- Steps for people who [come from another font](docs/USER-MANUAL.md#coming-from-another-font).
- All fonts may be embedded in a document.
- CI checks the licence of each file and the number of packages, and builds and uses the container for editors. [How to check who signed](docs/VERIFYING.md).
- A [page](docs/USER-MANUAL.md) for people who only want to use the fonts.
- Packages for three systems: recipes for Arch, Debian and Fedora are in `pkg/`. CI builds, installs, uses and removes each of them.
- A release makes itself from a signed tag, as a draft: the source, a list of its files, checksums and who built them. Without a tag it is a trial.
- Pages for [decisions](docs/adr/README.md) and [dependencies](docs/DEPENDENCIES.md), and each check of CI with its command.
- `make install` takes a `PREFIX`, `make uninstall` removes what it wrote, and a [page](docs/packaging.md) is for those who package the fonts.
- Reserve the font name Beonux. Everyone may change the fonts and share them, under another name.
- Every font in one place: Beonux Sans, Beonux Sans Mono, 170 language, symbol and emoji fonts, and the brand lettering with Beonux Edition.
- Check the measurements of every font with Lean.
- Install the brand lettering with the system.
- Give normal text a whole x. The cut belongs to titles, in Beonux Display and the brand lettering.
- Draw Beonux Display, a face for titles in nine weights with italics. It has the characters and widths of Beonux Sans, fuller curves and an x with four arms, and Lean checks their proportions. The original lettering moves to `fonts/beonux-lettering`.
- Add Beonux Serif for long reading and Beonux Serif Display for titles, each in eight weights with italics. They are adapted from Source Serif 4, their capitals and lines are as high as in Beonux Sans, and only the X and x of titles have four arms. Lean checks the line, the script sizes and the openings.
- Give Beonux Sans Mono six weights with italics, from Light to Heavy. The four styles from before are unchanged.
- Follow standards v0.0.27. Diagrams say what they show, in light and dark, and a check keeps them so.
- Run every line of every Python program in a test. `make coverage` checks it, also in CI.
- Fuzz the program that measures a font for Lean: whatever the font, only known rules with whole numbers come out. ClusterFuzzLite runs it on every pull request and each night.
- Time every family with `make bench`.
