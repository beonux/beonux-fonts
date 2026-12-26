# Beonux Fonts Agent Instructions

This repository is the only source of the Beonux fonts. Other Beonux repositories take their fonts from here.

Until the January 1, 2027 launch merge to `origin/main`, keep all release work on `feat/v0.0.1`. Do not increment the release version or merge the launch PR before then.

- **Versioning:** Starts at `0.0.1` and increments by `0.0.1`.
- **Branching:** Work on `feat/v<next-version>`; `main` stays empty until PR merge.
- **Fonts:** Never edit a file in `fonts/`. Change its build script and run `make fonts`.
- **Credit:** Beonux Sans is adapted from Inter and the language fonts from Noto. Never describe them as drawn from scratch.
- **Verification:** Run `make test prove reproduce` after a change to a font or a script.
