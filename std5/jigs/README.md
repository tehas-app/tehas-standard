# std5 jigs

The jigs this line defines (repository.md §10), each a folder of
`jig.toml`, `spec.schema.toml` and `templates/`. A repository vendors
one byte for byte into `.tehas/jigs/<name>/` and lists it in
`.tehas/jigs/jigs.toml` with `source = "std5"`.

| Jig | Writes | Rule |
| --- | --- | --- |
| `binary` | a program's C10 test (generated); a new program's `main.rs` (scaffold) | contracts.md C10 |
| `contract` | `api/<name>.schema.json` and its first sample (scaffolds) | C2 |
| `feature` | the `[features.<name>]` tables of `.tehas/features.toml` (region) | C11 |
| `record` | a dated plan or spec with its status line (scaffold) | repository.md §2.3 |
| `port` | a Rust port's trait, its `Faulty` wrapper and `run_laws` (generated); the module and the law stubs (scaffolds) | coding.md R5 to R7 |

They are the reference jigs of tehas-jig v0.1.0, byte for byte. Their
tests, fixtures and the program are in
[tehas-app/tehas-jig](https://github.com/tehas-app/tehas-jig) at that
tag. A minor of this line that changes a jig changes its `version`.
