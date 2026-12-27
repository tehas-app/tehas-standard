- `scripts/check.py` refuses a named stamp of a line from std4 too
  (`std5.8`), where it knew only `vN.M`, and it names a stamp that
  VERSIONS.md's table writes and no tag holds: each date a row of a line
  from v3 writes as code is a date tag stamping a version of that line.
  A removed date tag passed before. The script has tests of its own,
  `scripts/check_test.py`. It changes no rule.
