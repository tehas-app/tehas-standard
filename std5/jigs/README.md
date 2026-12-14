# std5 jigs

The jigs this line defines (repository.md §10), each a folder of
`jig.toml`, `spec.schema.toml` and `templates/`. A repository names one in
`.tehas/jigs/jigs.toml` with `source = "std5"`. A follower reads it here,
at the line's latest stamp; a frozen repository vendors it with
`tools/dot_tehas.py sync`, pinned in `[sha256]`.

| Jig | Writes | Rule |
| --- | --- | --- |
| `binary` | a program's C10 test (generated); a new program's `main.rs` (scaffold) | contracts.md C10 |
| `contract` | `api/<name>.schema.json` and its first sample (scaffolds) | C2 |
| `feature` | the `[features.<name>]` tables of `.tehas/features.toml` (region) | C11 |
| `record` | a dated plan or spec with its status line (scaffold) | repository.md §2.3 |
| `port` | a Rust port's trait, its `Faulty` wrapper and `run_laws` (generated); the module and the law stubs (scaffolds) | coding.md R5 to R7 |
| `jig` | a new jig of the repository's own, listed in `jigs.toml` by a region | repository.md §10 |

`program.toml` names the tehas-jig release these jigs need. The jigs'
tests and fixtures, and the program, are in
[tehas-app/tehas-jig](https://github.com/tehas-app/tehas-jig). A stamp that
changes a jig changes its `version`.
