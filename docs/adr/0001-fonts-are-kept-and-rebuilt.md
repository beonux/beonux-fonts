<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# ADR 0001: The fonts are kept in Git and rebuilt byte for byte

- **Status:** Accepted
- **Date:** 2026-12-27
- **Decided by:** Sebastien Rousseau

## Context

A font is a large binary file. A reader of a change cannot see what is in it, and a build at the reader's side needs a network, Python and many minutes.

## Decision

The finished fonts are kept in the repository. `make reproduce` fetches each public design at a fixed commit, compares its SHA-256, builds every font again and compares it with the kept one. CI does this for every change.

## What follows

- A package copies the files and builds nothing.
- A font that was edited by hand is found, because the rebuild differs.
- The repository is large: the fonts take more than 100 MB.
- The brand lettering is original artwork without an outside source, and is left out of the comparison.
