- `tools/dot_tehas.py` writes and removes only plain paths inside the
  repository, and a run that is refused has changed nothing. `sync`
  refuses a symlink on any part of a path it would write, where it
  checked only the last part and wrote through a linked folder. It
  refuses a pinned path with an empty, `.` or `..` part, where it removed
  the tracked file such a path named. `sync` and `migrate` read every file
  and check every path before the first write or move: `migrate` refuses a
  `.tehas/tehas.toml` or `.tehas/architecture.toml` that is there and not
  tracked, and a file to rewrite that is not UTF-8, where each left the
  repository half moved. The tool's tests cover each case. It changes no
  rule.
