- `std5/checks/rust.toml`: `github-rest` counts `--json` only as an argument
  of `gh`, with the fields after it, on the same line or the next, in Rust
  or in Python. The flag of the same name of another program no longer
  counts, so a part's count may fall and its `max` with it. The change binds
  on 2027-01-11; until then a count that has moved is a warning.
