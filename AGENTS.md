# Beonux Fonts Agent Instructions

This repository is the only source of the Beonux fonts. Other Beonux repositories take their fonts from here.

Until the owner says that 0.0.1 is ready and merges its pull request to `origin/main`, keep all release work on `feat/v0.0.1`. It has no date. Do not increment the release version or merge that pull request before then.

- **Versioning:** Starts at `0.0.1` and increments by `0.0.1`.
- **Branching:** Work on `feat/v<next-version>`; `main` stays empty until PR merge.
- **Fonts:** Never edit a file in `fonts/`. Change its build script and run `make fonts`.
- **Credit:** Beonux Sans is adapted from Inter and the language fonts from Noto. Never describe them as drawn from scratch.
- **Verification:** Run `make test prove reproduce` after a change to a font or a script.
