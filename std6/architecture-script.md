# The canonical architecture script, std6

`scripts/architecture.py` is one file, the same in every repository that
follows tehas-standard v2 or later. It knows no language and no repository:
what it checks is the repository's own `architecture.toml`. Python 3.11 or
later and git, no network, no dependencies.

## Its home

The canonical copy lives in tehas-standard at `tools/architecture.py`, with
its tests (`tools/architecture_test.py`). A tag of tehas-standard ships one
copy. A repository copies it byte for byte at the tag it follows, and its
first line after the docstring names that tag:

```
# tehas-standard std6
```

The `architecture` job checks the file's sha256 against the one the tag
publishes (`tools/architecture.py.sha256`), so a local edit can't pass as
the canonical script. A change to the script is a pull request in
tehas-standard and a minor or a major, by the size of the step. Repositories take it by copying the new tag's file.

## What std6 changes

std6 adds no mechanical check. It keeps the three that std5 added, required
where they apply as v3's are (at any `max`, with a `why` above 0):
`kit-dom-outside-render` (R11) where the repository has pages or views, and
`model-imports` and
`model-property-test` (R13) where it has pages, views or a plugin's core
([coding.md](coding.md) R11, R13). Its other rules are run by the release
gate and the tagging tool (the proofs, the property tests at their
larger number) and asked in review. A check may be filed under R1 to
R19. R17 to R19 ([coding.md](coding.md) §11) have no mechanical check:
they are asked in review, and no check is required for them. Two of the three are counted by the script's standard counters,
named with `standard`, as `rust-inward` and the others are: `model-imports`
by `js-inward`, its `only` the models and pure modules
(`**/*.model.js`, `**/*.pure.js`, `**/*.pure.ts`), and
`model-property-test` by `js-property-test`, one place for each model or
pure module that no file matching its `only` (the test files) names
beside an import of fast-check. The std6 script knows the line `std6` and its stamps as the v3
script knows `v3`, holds a repository at `std6` to every check it holds
one at `std5` to, and refuses a later major by name.

From std4 a major is named `stdN`, so a version of the standard is never
read as a release of a product (`v2.2.0`). The majors before it keep
their names, `v1`, `v2` and `v3`, in their directories, tags and
history. A pointer MAY write `std2` or `std3` for `v2` or `v3`: the
script reads them as the same lines, and `AGENTS.md` may name either
spelling. A pointer that writes `v4` or later is refused, naming the
`stdN` to write.

## What v3 changes

The v2 script knows `STANDARDS = {"v1", "v2"}` with `ENFORCED = "v2"`, and
skips every check when the value found is not `ENFORCED`. A repository at
`v3` would then pass with nothing checked. The v3 script:

1. **Knows the versions up to its tag**, majors and minors (a minor is
   `vN.M`, ordered by number, so `v2.9` is below `v2.10`; `M` runs from
   1 in frozen history and from 0 in a living line): `v1`, `v2`,
   `v2.1`, ..., the line `v3`, followed or frozen with `stamp`, and the
   stamps `v3.0`, `v3.1`, ... The pointer and its two shapes are
   defined in [repository.md](repository.md) §1: `version = "v3"` alone
   follows the line, and each run resolves the line's latest stamp;
   `stamp = "<date tag>"` beside it freezes the run at that stamp. A run
   prints the stamp it resolved or was frozen at. A value it does not know is refused by
   name ("this script is tehas-standard v3; take the script of v4 for v4"),
   never skipped.
2. **Enforces in order.** The checks run at `v2` and every later version.
   `v1`, or no file, is skipped and passes, saying so; `--force` runs the
   checks anyway.
3. **Knows what each version adds.** At `v3` and later it requires R11 to
   R14's checks in `architecture.toml` where they apply: the `kit-*` and
   `vendor-unlisted` checks where the repository has pages or views,
   `ts-strict` and the escape counts for each language present,
   `model-pure`, and `plugin-provider` for a plugin. A check may hold a
   `max` above 0 with a `why`; it may not be missing. A check's `rule` may
   name any rule of the version found: `R1` to `R14` at `v3` (the v2
   script knows only `R1` to `R10`), so a check is filed under its true
   rule; a rule the version does not have is refused by name. "Pages or
   views" is read from the files: any tracked `.html`, JavaScript or
   TypeScript outside `vendor/`, `node_modules/` and a plugin's `dist/`.
   This fails closed: a repository with only a script needs the checks
   too, at `max = 0`. "Each language present" counts Python, so every
   repository has `py-escape`, since it carries this script. A check whose
   `files` match no tracked file fails at `v3` (it would pass forever) and
   only warns at `v2`.
4. **Knows a plugin's layout.** In a repository with `tehas-plugin.json`,
   R11 to R14's checks read `src/`. `dist/` is left to the host's checks and
   the `plugin` job.
5. **Reads the pointer** `.tehas/tehas.toml`, else `tehas.toml` at the
   root, once, its `[standard]` table: `url`
   must be tehas-standard's and `version` one the script knows; an
   unknown key there is refused, other tables are left alone, and a file
   with no `[standard]` table is refused. The old
   one-line `.tehas/coding-standard` is read only where it says `v1`. Both at
   once is refused. Replacing the old file with the new one is not a
   deletion.
6. **Checks `[platform]`**: each key one it knows (`rust`, `typescript`),
   each value a major this version allows (`"1.x"`, `"7.x"`), and each exact
   pin in the repository's own files within that major. It reads the
   pins from these places, the same in every repository: `channel` in
   `rust-toolchain.toml` or `rust-toolchain`; `RUST_VERSION=` and
   `TSC_VERSION=` in a `versions.env` at the root or one directory down;
   `RUST_VERSION:`, `TSC_VERSION:` and `typescript@X` in
   `.github/workflows/`; `typescript` in the root `package.json`. A pin
   outside its major fails, and so does a pin of a toolchain `[platform]`
   does not name: a repository lists every toolchain it pins. A floating
   value (`stable`, `^7`) or no pin at all is noted, not failed. A
   repository keeps its pins in these places; one kept elsewhere is
   moved, not added to the script.
7. **Checks `AGENTS.md`** names the same tehas-standard version as
   `[standard] version`.
8. **Refuses a `--base` that is not a commit** in the repository, and reads
   the base's files by their git mode, so a symlink or directory there is
   named.
9. **Refuses a downgrade.** With `--base`, a `[standard] version` lower than the base's fails, naming both. Removing the file counts as writing `v1`. A base whose
   pointer is there but cannot be read needs a head at least as high as
   any version that broken text spells out, and at least `v2`. A base
   is read in the form it was written in: a bare `version = "v3"` with
   no `stamp` that still pins vendored libraries, the v3 draft's form
   from before the line had stamps, is read as that draft, below every
   stamp of the line, and lends its libraries like any other base. At
   the head that form is refused: a follower vendors no library, and a
   repository that keeps them freezes with `stamp`.
10. **Keeps v2's rules for the test itself:** ratchets that fail above and
   below their `max`; with `--base`, a raised `max`, a removed check or a
   changed scope needs a new `why`.

## Its tests

`architecture_test.py` gains, at least:

- `v3` is enforced, not skipped;
- the line `v3` with no `stamp` follows: each run resolves the line's
  latest stamp and prints it. With a standard of two stamps whose head
  has moved to the second, a follower is checked at the second and a
  repository with `stamp` set to the first is still checked at the
  first, each run naming its stamp;
- `v3` frozen at a stamp is enforced with the checks `v3/coding.md`
  names in that stamp's tree;
- `v4`, which the v3 script does not know, is refused by name;
- at `v3` a check with `rule = "R11"` (and `R12` to `R14`) is accepted, `R15`
  is refused by name, and at `v2` `R11` is refused;
- `v3` with a required check missing fails and names the check;
- in a plugin repository, a `kit-solid-import` match in `dist/` is not
  counted, one in a `src/` view file is allowed, and one elsewhere in
  `src/` (a driver) is counted;
- with `--base` at `v3`, writing `v2` fails, and so does deleting the
  file;
- a base at the draft's bare `v3`, with library-defined checks, and a
  head at `v3.0`: `--base` passes with the base's checks read;
- `v2` in the old name `.tehas/coding-standard` is refused and asks for
  the rename; `v1` there passes; keeping both fails;
- a file whose hash is not the tag's fails.

## When it lands

In each repository of the first three parts, byte for byte and in step,
before any of them writes `v3`. The plugin starter and our own plugins copy
the same file at the same hash.
