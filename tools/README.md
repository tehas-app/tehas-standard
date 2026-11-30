# Tools

- `api_changes.py`: the API changes between two commits of a part
  (contracts C3).
- `architecture.py`: the architecture script. It runs v2 and v2.1 and the
  draft v3 (coding standard §4 and §5, and
  [v3/architecture-script.md](../v3/architecture-script.md)), with its
  tests in `architecture_test.py`. It knows no repository: what it checks
  is the repository's own `.tehas/architecture.toml` (or `architecture.toml`
  at the root, before the move), merged with the check libraries the
  repository vendors ([v2.1/coding.md](../v2.1/coding.md) §4.2).
- `dot_tehas.py`: moves a repository to `.tehas/` (`migrate`) and takes a
  version (`sync`), with its tests in `dot_tehas_test.py`
  ([v2.1/coding.md](../v2.1/coding.md) §4.4).

## Taking the architecture script

A repository copies the scripts it runs byte for byte from the tag of the
version it follows, into `scripts/`, and never edits its copies.

**From v2.1** the copy is made by `dot_tehas.py`, and the pointer pins it:

```
python3 -I dot_tehas.py migrate --version v2.1 --root <repository>   # the move, once
python3 -I dot_tehas.py sync --version <tag> --root <repository>     # each later version
```

Each fetches tehas-standard at the tag (a shallow `git fetch` of the
public repository, no token), copies the libraries and scripts the
repository uses, writes their sha256 in `.tehas/tehas.toml`, and runs the
architecture script. The script then refuses any vendored file that
differs from its hash, so CI needs no network. A repository vendors only
the scripts it runs (in CI or in its own verify script).

**At v2** the copy was made by hand from the `v2` tag (sha256
`485a7e639236c5236e542ff7fb2c9b9d815fcb7646745cbdb5c89f180cd0452b`), and
checked against that tag's `architecture.py.sha256`:

```
git -C tehas-standard show v2:tools/architecture.py > <repository>/scripts/architecture.py
cd <repository>/scripts && sha256sum architecture.py
```

`tools/architecture.py.sha256` here is the hash of the script on this
branch. The tests may be copied the same way to
`scripts/architecture_test.py`. A change to the script is a pull request
here, with a new hash; repositories take it with the next version.

The script's own run is its CI job: `python3 -I scripts/architecture.py`,
with `--base <the pull request's base>` on a pull request. A run without
`--base` compares with nothing, so a workflow that wants the downgrade
guard on a push passes the push's previous commit as `--base`.
