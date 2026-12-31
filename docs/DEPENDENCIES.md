<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# Dependencies

What this repository takes from elsewhere, and why. To install the fonts you need nothing but `make`.

## In the fonts

| Design | Why it is there |
| :--- | :--- |
| Inter 4.1 | Beonux Sans, Display and Mono are adapted from it. |
| Source Serif 4 | Beonux Serif is adapted from it. |
| Noto | 170 fonts for other scripts, symbols and emoji. [script-fonts.tsv](../scripts/script-fonts.tsv) lists each one with its commit and SHA-256. |

Each is under the SIL Open Font License, and the `OFL.txt` of a family names its authors.

## To work on them

| Program | Why it is there |
| :--- | :--- |
| `fonttools` 4.69.1 | Reads, changes and writes a font. The version is fixed, because another one may write other bytes. |
| `brotli` 1.2.1 | Packs the fonts for websites (WOFF2). |
| uv | Runs Python with these two, and leaves the Python of the computer alone. CI installs them by digest instead. |
| Lean | Checks the measurements. The version stands in [lean-toolchain](../proofs/lean-toolchain). |
| `ruff` | Finds faults in the Python programs. CI installs the version that [ruff.txt](../.github/ruff.txt) pins by digest. |
| reuse 6.3.0 | Checks that every file names its licence, in `make licences`. |
| rust-code-analysis-cli 0.0.25 | Counts how hard a function is to read, in `make complexity`. |
| `atheris`, in ClusterFuzzLite | Sends made-up fonts to the program that measures. It runs on GitHub only. |

## In CI

Every action is pinned to a commit, and the images of Debian, Fedora and Arch to a digest. Dependabot proposes newer actions.

[dependency-baseline.json](../dependency-baseline.json) holds the number of packages, which may only get smaller. The container for editors starts from Ubuntu 26.04, by its digest.
