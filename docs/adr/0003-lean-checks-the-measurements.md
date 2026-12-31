<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# ADR 0003: Lean checks the measurements of the finished fonts

- **Status:** Accepted
- **Date:** 2026-12-27
- **Decided by:** Sebastien Rousseau

## Context

Families that stand side by side have to agree: the height of the capitals, the widths, the openings. A person sees a fault late, and a test of the build script says nothing about the file that comes out.

## Decision

`make prove` measures the finished fonts and writes the numbers as Lean statements. Lean checks that the rules hold for them. The numbers are written anew each time and are not kept.

## What follows

- A rule stands in one place, `proofs/BeonuxFontsProofs/Typography.lean`.
- That the numbers are those of the font rests on `scripts/prove-fonts.py` and fontTools. A fuzz target sends made-up fonts to that program.
