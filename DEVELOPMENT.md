# Development (beonux-fonts)

You need Git, Make and [uv](https://docs.astral.sh/uv/). `make prove` also needs the Lean toolchain named in `proofs/lean-toolchain`. [Dependencies](docs/DEPENDENCIES.md) says why each is there.

## Each Check in CI, and How to Run It Here

| Check | Command | What it holds |
| :--- | :--- | :--- |
| Check & Test | `make test` | The README, checksums and sources; then every font: its name, credit, licence and characters |
| | `make coverage bench` | Every line of every Python program runs in a test. The room each family takes, and how long a font needs to open |
| Rebuild every font from source | `make reproduce` | Every font equals its rebuild, byte for byte, and lines keep the length they have in Inter. Needs a network |
| Lean 4 | `make prove` | The measurements of every font |
| Staged install | `make verify-install` | `make install` writes every listed font and its licence, unchanged |
| Package for Debian, Fedora, Arch | `scripts/release.sh source`, `scripts/release.sh sums`, then the command in [pkg/try.sh](pkg/try.sh) | The package builds, brings the right files, is found by fontconfig, and leaves nothing when it is removed. Needs Docker |
| No function gets harder to read | `make complexity` | Needs `cargo install --locked rust-code-analysis-cli --version =0.0.25` |
| Python lint | `ruff check .` | Faults that ruff finds, by [ruff.toml](ruff.toml) |
| Licence of every file | `make licences` | Needs reuse 6.3.0 |
| Release | `scripts/release.sh twice` | The same commit gives the same files |

`make fonts` rebuilds every font and replaces the files in `fonts/`. CodeQL, Scorecard and the fuzzing run on GitHub only.

[.pre-commit-config.yaml](.pre-commit-config.yaml) runs `make check` before a commit and `make test` before a push. The container in [.devcontainer](.devcontainer) has every program for both, and CI builds and uses it.

## Release

A signed tag `vX.Y.Z` starts [release.yml](.github/workflows/release.yml). It asks whether the checks of that commit passed, writes the files, attests who built them, and leaves a draft that the owner publishes. Without a tag the same steps are a trial: start the workflow by hand, or change one of its files on a `night/` branch. A trial keeps its files for a week and publishes nothing.

## More

[Architecture](docs/ARCHITECTURE.md), [decisions](docs/adr/README.md), the [runbook](docs/RUNBOOK.md), the [threat model](docs/THREAT_MODEL.md) and the rules in [AGENTS.md](AGENTS.md), with versions in steps of `0.0.1`.
