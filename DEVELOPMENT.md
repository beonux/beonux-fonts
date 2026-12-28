# Development (beonux-fonts)

You need [uv](https://docs.astral.sh/uv/) and Git. `make prove` also needs the Lean toolchain named in `proofs/lean-toolchain`.

| Command | What it does |
| --- | --- |
| `make check` | Checks the README, the checksums and the list of sources. |
| `make test` | Opens every font and checks its name, credit, licence and characters. |
| `make coverage` | Fails if a line of a Python program in `scripts/` never runs in a test. |
| `make prove` | Checks the measurements of every font with Lean. |
| `make reproduce` | Rebuilds every font from its public source and compares it byte for byte. |
| `make fonts` | Rebuilds every font and replaces the files in `fonts/`. |
| `make install DESTDIR=…` | Copies the Beonux Sans fonts and licences into a system tree. |

See `AGENTS.md` for repository rules and versioning (`0.0.1` increments).
