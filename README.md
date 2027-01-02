<!-- SPDX-License-Identifier: (MIT OR Apache-2.0) AND OFL-1.1 -->

<p align="center">
  <img src="https://cloudcdn.pro/beonux-icons/v1/logos/beonux-icons.svg" alt="Beonux b logo" width="128" />
</p>

<h1 align="center">beonux-fonts</h1>

<p align="center">
  One type family for the whole desktop, from the clock to the terminal, with companions for other languages.
</p>

<p align="center">
  <a href="https://github.com/beonux/beonux-fonts/actions"><img src="https://img.shields.io/github/actions/workflow/status/beonux/beonux-fonts/ci.yml?event=pull_request&amp;style=for-the-badge&amp;logo=github" alt="Build" height="28" /></a>
  <a href="https://github.com/beonux/beonux-fonts/tree/main"><img src="https://img.shields.io/badge/source-v0.0.1-fc8d62?style=for-the-badge&amp;logo=github" alt="Source v0.0.1" height="28" /></a>
  <a href="DEVELOPMENT.md"><img src="https://img.shields.io/badge/docs-guide-4349C8?style=for-the-badge&amp;labelColor=555555&amp;logo=readthedocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/beonux/beonux-fonts"><img src="https://img.shields.io/ossf-scorecard/github.com/beonux/beonux-fonts?style=for-the-badge&amp;label=OpenSSF%20Scorecard&amp;logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="https://www.bestpractices.dev/projects/19063"><img src="https://img.shields.io/cii/percentage/19063?style=for-the-badge&amp;label=OpenSSF%20Best%20Practices&amp;logo=openssf" alt="OpenSSF Best Practices" height="28" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-OFL--1.1-blue.svg?style=for-the-badge" alt="Font licence: OFL-1.1" height="28" /></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/Python-93450a.svg?style=for-the-badge&amp;logo=python" alt="Python" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/beonux-shell/v1/images/demo-1200-0.0.1.webp" alt="The Beonux desktop: the launcher and the control centre open, then the colours change from dark to light." width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install)
- [Requirements](#requirements)
- [Quick Start](#quick-start)

**The beonux-fonts ecosystem**

- [The beonux-fonts ecosystem](#the-beonux-fonts-ecosystem)

**Font reference**

- [Capabilities at a glance](#capabilities-at-a-glance)
- [Ecosystem comparison](#ecosystem-comparison)
- [Benchmarks](#benchmarks)
- [Features](#features)
- [Configuration](#configuration)
- [Examples](#examples)

**Operational**

- [When not to use beonux-fonts](#when-not-to-use-beonux-fonts)
- [Development](#development)
- [Security](#security)
- [Documentation](#documentation)
- [Stability guarantees](#stability-guarantees)
- [License](#license)

---

## Install

The Beonux image supplies these fonts. To use them elsewhere, clone this repository and open the files you want from [fonts](fonts).

```sh
git clone --depth 1 https://github.com/beonux/beonux-fonts.git
cd beonux-fonts
```

To use them in a document, a design or on a website, read the [user manual](docs/USER-MANUAL.md). It is also [in the Beonux handbook](https://docs.beonux.com/manuals/fonts/) from release 0.0.1 on.

On Linux, `sudo make install PREFIX=/usr/local` puts the six families of the system in place, and `sudo make uninstall PREFIX=/usr/local` takes them away. [Packaging](docs/packaging.md) is for those who bring them to a distribution.

---

## Requirements

Any system that reads TrueType fonts can use them. The emoji font stores colour bitmaps, which Linux and Android draw. To rebuild or test the fonts you need Git, Make and [uv](https://docs.astral.sh/uv/).

---

## Quick Start

Copy the system fonts into a folder and look at them before you install anything.

```sh
stage=$(mktemp -d)
make install DESTDIR="$stage"
ls "$stage/usr/share/fonts"
```

---

## The beonux-fonts ecosystem

Start with the [Beonux website](https://beonux.com/) for a tour of the desktop, or read the [USB guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) to try it on your computer.

| Component | Purpose | Use case |
| :--- | :--- | :--- |
| [beonux.github.io](https://github.com/beonux/beonux.github.io) | The website, beonux.com. | Discover |
| [beonux-wiki](https://github.com/beonux/beonux-wiki) | The handbook, from the first start to troubleshooting. | Discover |
| [beonux-typography](https://github.com/beonux/beonux-typography) | How Beonux uses type, as a website in English and French. | Discover |
| [beonux-core](https://github.com/beonux/beonux-core) | The system image, its installer and its image tests. | Install |
| [beonux-mac](https://github.com/beonux/beonux-mac) | A Mac app that puts Beonux beside macOS. In preparation. | Install |
| [beonux-iso](https://github.com/beonux/beonux-iso) | The earlier builder of a live USB key. Archived: beonux-core does this now. | Install |
| [beonux-calamares](https://github.com/beonux/beonux-calamares) | The earlier graphical installer. Archived: beonux-core does this now. | Install |
| [beonux-shell](https://github.com/beonux/beonux-shell) | The top bar, dock, launcher, control centre and lock screen. | Desktop |
| [beonux-makiniri](https://github.com/beonux/beonux-makiniri) | The window manager of Beonux, and a Mac app with the same layout. | Desktop |
| [beonux-settings](https://github.com/beonux/beonux-settings) | System Settings, one app for every setting. | Desktop |
| [beonux-ai](https://github.com/beonux/beonux-ai) | The offline assistant, off until you turn it on. | Desktop |
| [beonux-fonts](https://github.com/beonux/beonux-fonts) | Beonux Sans, its terminal cut, and fonts for other languages. | Desktop |
| [beonux-icons](https://github.com/beonux/beonux-icons) | The icons, for light and dark. | Desktop |
| [beonux-wallpapers](https://github.com/beonux/beonux-wallpapers) | The wallpapers, each for light and dark. | Desktop |
| [beonux-plymouth](https://github.com/beonux/beonux-plymouth) | The picture while the computer starts. | Desktop |
| [beonux-common](https://github.com/beonux/beonux-common) | The code that the Beonux apps share. In preparation. | Apps |
| [beonux-preview](https://github.com/beonux/beonux-preview) | Pictures and PDF files. In preparation. | Apps |
| [beonux-video](https://github.com/beonux/beonux-video) | Video Player. In preparation. | Apps |
| [beonux-music](https://github.com/beonux/beonux-music) | Audio Player. In preparation. | Apps |
| [beonux-terminal](https://github.com/beonux/beonux-terminal) | Terminal, for people who type commands. In preparation. | Apps |
| [beonux-calculator](https://github.com/beonux/beonux-calculator) | Calculator, with exact fractions, units and a list of sums. In preparation. | Apps |
| [beonux-app-store](https://github.com/beonux/beonux-app-store) | Apps: find and get what does a task. In preparation. | Apps |
| [beonux-calendar](https://github.com/beonux/beonux-calendar) | Calendar, kept in one file on the computer. In preparation. | Apps |
| [beonux-clock](https://github.com/beonux/beonux-clock) | Clock: world times, alarms, a stopwatch and timers. In preparation. | Apps |
| [beonux-qr](https://github.com/beonux/beonux-qr) | QR codes, as a Rust library. | System |
| [beonux-passkey](https://github.com/beonux/beonux-passkey) | Passkeys kept on the computer. In preparation. | System |
| [beonux-decisions](https://github.com/beonux/beonux-decisions) | The rules for updates and for going back, with their proofs. | System |
| [beonux-upgrade](https://github.com/beonux/beonux-upgrade) | Updates: look for one, try it, keep it or go back. | Maintenance |
| [beonux-recovery](https://github.com/beonux/beonux-recovery) | Tools that repair a computer that does not start. | Maintenance |
| [beonux-press](https://github.com/beonux/beonux-press) | Pictures, artwork and facts for reviewers. | Project |
| [beonux-inventory](https://github.com/beonux/beonux-inventory) | Search everything that Beonux is made of. | System |
| [beonux-i18n](https://github.com/beonux/beonux-i18n) | The words of every translation, their style rules and one check. | Project |
| [.github](https://github.com/beonux/.github) | The page of the organisation and the rules of the community. | Project |

---

## Capabilities at a glance

| Folder | What it is for | Adapted from |
| :--- | :--- | :--- |
| [beonux-sans](fonts/beonux-sans) | Reading, controls and small labels, in Latin, Greek and Cyrillic | Inter 4.1 |
| [beonux-sans-mono](fonts/beonux-sans-mono) | Terminals and code, in six weights with italics | Beonux Sans |
| [beonux-sans-languages](fonts/beonux-sans-languages) | 170 fonts for other scripts, symbols and emoji | Noto |
| [beonux-display](fonts/beonux-display) | Titles, in nine weights with italics | Beonux Sans |
| [beonux-serif](fonts/beonux-serif) | Long reading and quiet titles, in eight weights with italics | Source Serif 4 |
| [beonux-edition](fonts/beonux-edition) and [beonux-lettering](fonts/beonux-lettering) | Brand lettering and the drawings it comes from | Original drawings |
| [web](fonts/web) and [print](fonts/print) | WOFF2 files for websites and fixed cuts for documents | The fonts above |

---

## Ecosystem comparison

| Project | Start here for | What you get |
| :--- | :--- | :--- |
| Beonux fonts | One look across a desktop and terminal | Inter and Noto designs, matched in size under one name |
| [Inter](https://github.com/rsms/inter) | The original text face | More optical sizes and features, and wide app support |
| [Noto](https://fonts.google.com/noto) | The original language designs | More weights, widths and serif styles |

---

## Benchmarks

| Measure | Result | Where it comes from |
| :--- | ---: | :--- |
| Fonts in this repository | 225 files | [SHA256SUMS](fonts/SHA256SUMS) |
| Language, symbol and emoji fonts | 97 MB | `make fonts` |

---

## Features

### One family, many scripts

Beonux Sans draws Latin, Greek and Cyrillic. When text needs another script, the system picks the matching font, such as Beonux Sans Arabic or Beonux Sans JP. Most are scaled so their letters sit level with Beonux Sans. East Asian characters keep their full square.

### Every file can be traced

`make reproduce` downloads the public Inter and Noto designs, checks their digests, rebuilds the fonts and compares every byte. The brand lettering is original artwork, so it has no outside source.

### Measured by Lean

`make prove` reads the measurements from every font and checks them with Lean. The [typography guide](docs/TYPOGRAPHY.md) says exactly what is proved.

---

## Configuration

The rule that picks a font for each language is [60-beonux.conf](https://github.com/beonux/beonux-core/blob/main/mkosi.extra/etc/fonts/conf.d/60-beonux.conf) in beonux-core. The [typography guide](docs/TYPOGRAPHY.md) lists sizes and weights for each role.

---

## Examples

See which font your system would use for Japanese.

```sh
fc-match "Beonux Sans:lang=ja"
```

---

## When not to use beonux-fonts

- **Rare Chinese characters.** About 68,000 rarely used ideographs are missing.
- **Italics outside Latin, Greek and Cyrillic.** The language fonts are upright.

---

## Development

```sh
make test prove reproduce
```

Change a font by changing its build script, never the file. The [development guide](DEVELOPMENT.md) lists each command.

---

## Security

Every outside design is pinned to a commit and a SHA-256 digest, and the build stops if one differs. Report a vulnerability through the [security policy](SECURITY.md), not a public issue.

---

## Documentation

- [Typography guide](docs/TYPOGRAPHY.md)
- [Packaging](docs/packaging.md): for the maintainers of a distribution
- [Development](DEVELOPMENT.md)
- [Contributing](CONTRIBUTING.md)
- [List of language sources](scripts/script-fonts.tsv)

---

## Stability guarantees

Family names stay the same. Before version 0.1.0, letter shapes and spacing can change between releases. Read the [changelog](CHANGELOG.md) before you update a document that depends on line breaks.

---

## License

The fonts are under the [SIL Open Font License 1.1](LICENSES/OFL-1.1.txt). Beonux Sans is adapted from Inter by The Inter Project Authors, and the language fonts from Noto by Google and its contributors. Each folder names its authors in `OFL.txt`. The build tools are under [MIT or Apache-2.0](LICENSE).
