<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# Runbook

What to do when something goes wrong with the fonts. Each step can be run by anybody with this repository.

## A Rebuild Differs

`make reproduce` names the font whose bytes are not those of `fonts/`.

1. Look whether the build script or `fonts/` changed: `git log -3 -- scripts fonts`.
2. If only a script changed, run `make fonts`, then `make test prove`, and commit both together.
3. If neither changed, compare the version of fontTools with the one in the [Makefile](../Makefile). Another version may write other bytes.
4. Never edit a file in `fonts/`.

## An Outside Design Is Gone or Differs

The build stops at the design whose SHA-256 is not the expected one. Do not change the number to make it pass.

1. Open the address in the script or in [script-fonts.tsv](../scripts/script-fonts.tsv). It names a commit, so its content cannot change.
2. If the address is gone, find the same commit at another place of the same project, and compare the SHA-256.
3. If the content differs at the same commit, treat it as an attack: stop, and report it as [SECURITY.md](../SECURITY.md) says. The kept fonts are not touched by it.

## A Font Shows a Wrong Letter

1. Find the family that draws it: `fc-match -s "Beonux Sans:charset=HEX" | head -3`.
2. Look whether the public design has the fault too. If so, it belongs to that project.
3. Otherwise add a test that names the letter, change the build script, and run `make fonts test prove`.

## A Bad Release

The files of a release never change. Publish the next version with the repair, and write into the notes of the bad one which version repairs it. `make uninstall`, or the package manager, takes the fonts away; the desktop falls back to its other fonts.

## A Check in CI Fails

[DEVELOPMENT.md](../DEVELOPMENT.md) has the command for each check. Run it, repair the cause, and never lower a limit.
