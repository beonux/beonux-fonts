<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# ADR 0004: A line set in Inter keeps its length

- **Status:** Accepted
- **Date:** 2026-12-31
- **Decided by:** Sebastien Rousseau

## Context

Beonux Sans took the l with a tail and the G with a spur from Inter with their own, wider places. So 23 characters were wider than in Inter, and three of four lines in our tests got another length. Whoever changed the font had to look at every label again.

## Decision

The l and the G are drawn within the widths of Inter's plain letters. No width, no kerning pair and no exchange of drawings differs from Inter 4.1.

## What follows

- `scripts/compare-inter.py` compares all of them with the original, at six weights and four sizes. It is a part of `make reproduce`, here and in CI.
- The tail of the l is shorter than the one Inter offers. The features `cv05`, `cv10` and `ss02` give the wide drawings.
- A new letterform that needs another width has to wait for a font with another name.
