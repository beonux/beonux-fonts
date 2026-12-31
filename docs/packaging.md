<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# For Those Who Package the Fonts

This page is for the maintainers of a distribution. The fonts have no release yet, and nobody packages them but Beonux itself. [`pkg/`](../pkg/) has recipes for Arch, Debian and Fedora that you may copy.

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

## Tested Recipes

CI builds each recipe on Debian, Fedora and Arch, installs the package, compares every file with what `make install` writes, uses it, and removes it again. To do the same here, with Docker:

```sh
scripts/release.sh source && scripts/release.sh sums
docker run --rm -e DISPOSABLE=1 -v "$PWD:/repo:ro" debian:trixie-slim /repo/pkg/try.sh debian
```

## Check a Release

`SHA256SUMS` lies beside each release, with a list of every source file, as SPDX (`.spdx.json`) and as CycloneDX (`.cdx.json`), and a `PKGBUILD` that holds the checksum. GitHub attests which commit and which workflow made them:

```sh
gh attestation verify beonux-fonts-VERSION.tar.gz --repo beonux/beonux-fonts
```

The same commit gives the same archive, byte for byte: `scripts/release.sh twice` makes it two times and compares.

## Problems

Please report a fault of the package itself to your distribution, and one of a font to [the issues](https://github.com/beonux/beonux-fonts/issues). [SECURITY.md](../SECURITY.md) says how to report a vulnerability.
