<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# For Those Who Package the Fonts

This page is for the maintainers of a distribution. The fonts have no release yet, and nobody packages them but [beonux-core](https://github.com/beonux/beonux-core/blob/main/packages/beonux-fonts/PKGBUILD), whose recipe you may copy.

## Licence

The fonts are under the SIL Open Font License 1.1. Each family has its own `OFL.txt`, which names the designs it comes from. The scripts are under `MIT OR Apache-2.0`. `reuse lint` passes.

"Beonux" is a Reserved Font Name. You may ship the files as they are under that name. If you change a font, also by a rebuild that gives other bytes, it needs another name.

## What It Needs

Nothing to build: the fonts are in the repository, and `make install` copies them. It needs only `make` and `install`.

```sh
make install DESTDIR="$PWD/package" PREFIX=/usr
```

`make uninstall` takes the same `DESTDIR` and `PREFIX`, and removes these files only.

## What It Installs

| Folder | What Is in It |
| :--- | :--- |
| `PREFIX/share/fonts/FAMILY` | the TrueType files of `beonux-sans`, `beonux-sans-mono`, `beonux-sans-languages`, `beonux-edition`, `beonux-display` and `beonux-serif` |
| `PREFIX/share/licenses/FAMILY` | the `OFL.txt` of each |

The folders `fonts/web`, `fonts/print` and `fonts/beonux-lettering` are for websites, print and the brand. They are not installed. No file changes which font a system chooses: that is a setting of your distribution.

## Check What You Got

`fonts/SHA256SUMS` lists every font, and `make check` compares them:

```sh
cd fonts && sha256sum --quiet -c SHA256SUMS
```

`make reproduce` fetches the public designs at fixed commits, builds every font again and compares it byte for byte. It needs a network, and [uv](https://docs.astral.sh/uv/) for Python with fontTools 4.69.1. The brand lettering is original artwork and is left out.

## Problems

Please report a fault of the package itself to your distribution, and one of a font to [the issues](https://github.com/beonux/beonux-fonts/issues). [SECURITY.md](../SECURITY.md) says how to report a vulnerability.
