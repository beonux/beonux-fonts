# Contributing to beonux-fonts

1. Branch from `main` as `feat/v<next-version>` (never commit directly to `main`).
2. Run `make check` locally and ensure all checks pass.
3. Add no unapproved third-party dependencies.
4. Open a pull request against `main`.

## Changing a font

Never edit a file in `fonts/` by hand. Change the script that builds it, run `make fonts`, then `make test prove`. Say in the commit message what changed in the drawing, because the diff cannot show it.
