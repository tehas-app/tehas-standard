- `std5/checks/rust.toml`: `github-rest` counts `--json` only as an argument
  of `gh`, with the fields after it, on the same line or the next, in Rust
  or in Python. The flag of the same name of another program no longer
  counts, and a flag and its fields on two lines count once, so a part's
  count may fall and its `max` with it. The change binds on 2027-01-04.
  Until then every difference between this check's count and its `max` is a
  warning, a rise included; the other checks bind as before.
