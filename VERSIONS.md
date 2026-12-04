# Versions

tehas-standard is versioned as a whole, in lines. A version has a
number, `v2.1`, `v3`, `v3.2`: a major is a line, a minor is a step
within one. One version holds the coding standard of that version and
the architecture, contract and plugin standards, the patterns they rest
on and the repository conventions valid with it; the standards are not
versioned apart.

Two eras sit in the tree, and each is read by its own rule. The
versions made before v3, `v1`, `v2` and `v2.1`, are frozen copies:
every version is a directory of its own and a date tag fixes it. From
`v3` a major is one living directory and a minor is a change to it
plus a stamp ([proposals/v4-living-line.md](proposals/v4-living-line.md);
its §8 records the owner's call of 2026-12-04: the living line begins
with `v3`, and v3's first stamp is `v3.0`).
A stamp is a pair of tags on one commit: the date tag, `2026-12-04`,
with `.2` and up for a further stamp the same day, and the named tag,
`v3.1`. The date tag tells the when; the name gives the where.

The numbers are not semantic versions. (A part's own releases are: its
external API follows Semantic Versioning, and it records its surface for
each minor release, [v3/contracts.md](v3/contracts.md) C3.)

- **A major** (`v4`) is the breaking move: it removes a rule, a check or
  a guarantee, changes what a rule requires, or reworks so much that the
  line may look nothing like the one before (v4 need not resemble v3).
  Breaking changes always go to a major, never onto a minor.
- **A minor** (`v3.1`) adds and refines only: a new rule, a sharpened
  check, a wording that says what was always meant. Nothing leaves a
  line on a minor; what a minor would take out opens a major instead.
  Which steps count as small is the owner's call.

Every version is a step forward from the one before. A part pinned to a
stamp takes its steps on purpose by raising its pointer; a part
pointing at a line takes the minor steps on its own, and the sync pull
request is the record of it. The deliberate raise stays only at
majors. Within a line nothing leaves; removals open a new major. For
example:

| Version | Rules it holds | What changed |
| --- | --- | --- |
| `v1` | A, B | the first line |
| `v1.1` | A, B, C | adds C |
| `v2` | A, B, C, D | adds D |
| `v3` | A, C, D | removes B |

`v1.1/` and `v2/` keep B as they were. A repository at `v2` is still
held to B; it stops being held to B when it writes `v3`. It never gets rid of B by going back to `v1` or by editing `v2/`.

**Even an undo is an upgrade.** A rule found to be a mistake, or bad, is
taken out by a new major, and the changelog says why. The new version
may hold exactly what an earlier one held: if `v4` undoes `v3`, it
holds A, B, C and D again, like `v2`, and it is still `v4`, with a
directory of its own. Repositories move up to it; none moves back to
`v2`.

## Directories, stamps and the living line

Two regimes live in this repository, and history keeps its own.

**Frozen history (`v1`, `v2`, `v2.1`).** Each version is one
directory: `v2/` and, for its minor, `v2.1/`. It holds every standard
of that version, complete: `v2.1/coding.md`, `v2.1/architecture.md`,
`v2.1/contracts.md`, `v2.1/patterns.md` and its check library. A
directory is never
edited once its version is tagged. A correction is a new version in a
new directory, copied whole; git history is not how a version is
found. `v2/` and `v2.1/` are frozen history and the living rule does
not reach back to them.

**Living lines (from `v3`).** A major is one directory that lives on
main: `v3/` holds the v3 line, `v3.0`, `v3.1`, `v3.2` and up. It holds
every standard of the line, complete: `v3/coding.md`,
`v3/architecture.md`, `v3/contracts.md`, `v3/plugins.md`,
`v3/repository.md`, `v3/patterns.md`, `v3/architecture-script.md`. The
directory is the standard's current text and technically always valid;
editing it is how the next version is written. A minor is a change to
the line's directory plus a stamp, and the change lands through a pull
request like anything else, so the review shows the change, not a
copy. A major is clearly separate: `v4/` is made once, complete,
planned from the diff of the line before, and then lives its own way.

- **A stamp is the version.** The named tag `v3.1` and the date tag on
  one commit are the whole frozen statement of `v3.1`: the `v3/`
  directory of that tree. A stamp never moves; a correction is the
  next minor. The first stamp of a line is `vN.0`.
- **The head is the line's current word.** The bare `vN` names no
  version: it is the line's head, a tag that only fast-forwards from
  one stamp to the next stamp whose round was clean. An unverified
  stamp advances nothing a follower is held to, and it stays
  unverified: its note never changes, so the head first appears at a
  later stamp whose round is clean.
- **Reading and following are two acts.** Reading the standard is
  reading main. Following a line with a pointer pins verified stamps:
  `version = "v3"` means the head's stamp, and every run records which
  stamp a line resolved to (`stamp = "v3.1"` beside it);
  `version = "v3.1"` is frozen. A follower's
  vendored files MUST hash to the line's head, or its architecture
  test fails naming `dot_tehas.py sync`.
- **`coding.md` is the line's root.** It names the other files valid
  with the line, so a pointer leads through the stamp's tree to
  `v3/coding.md` and that file to everything else.
- **Moving between lines is a diff of two directories.** A repository
  moving from `v3` to `v4` reads `diff -r v3 v4`, and each file's
  "Changes from" section, and plans its refactoring from that. Within
  a line the plan is the diff between stamps, `git diff v3.1 v3.2 --
  v3/`. Both stay readable for as long as any repository is at the
  older one.

**The v3 line's first steps.** v3's first stamp is `v3.0`, a pair: a
date tag and the named tag `v3.0` on one commit. The head `v3` exists
only after a clean round. Until a released reference declares v3 and
passes, there is no head to follow: a part that takes v3 pins the stamp,
`version = "v3.0"`, and raises it on purpose. A stamp stamped unverified
stays so, so the head first appears at a later stamp whose round is
clean, and from then a part may write `version = "v3"` and follow it.

[CHANGELOG.md](CHANGELOG.md) says what each tag changed.

## Tags

A stamp is a pair of tags on one commit, both annotated, both with the
version in their subject ("tehas-standard v3.1") and the version's
CHANGELOG.md entry in the body. The first is the date tag, in UTC: the
version stamped on 2026-12-04 is tagged `2026-12-04`, and when two
versions are stamped the same day the second takes `.2` and the third
`.3`; it tells the when. The second, for a living line, is the named
tag, `v3.1`; it gives the where, and resolution reads it, not the
dates. Frozen lines carry the date tag alone, as they always have; the
named tag comes in with the living line.

`scripts/tag.py` composes the note from the entry it already requires
before stamping, and when the round was clean it fast-forwards the
line's head onto the new stamp. A stamp never moves; the head is the
only moving tag, and only forward, only onto a clean stamp. Tag the
commit whose tree holds the complete version directory (frozen) or the
complete line directory (living).

`scripts/check.py` keeps the two guarantees apart. For frozen history
it reads each date tag, finds the version directories in its tree and
refuses any change to them since. For a living line the stamps are the
fixed things and main is not: a stamp's pair stays whole and on one
commit, the head sits at the line's latest stamp whose round was
clean, and the line's directory on main is complete and always valid;
nothing ties main to a stamp.

The standard is universal: nothing in it belongs to one program. Which
repositories stand as evidence that a version holds is each owner's own
choice. For tehas they are its three implementations - the factory, the
industry and the obeya - the standard's references, and `scripts/tag.py`
runs the rounds: `tag.py verify --repo DIR ...` prints each reference's
verdict without stamping, and `tag.py <version> --repo DIR ...` stamps
the version and records the round's verdict in the stamp's note.

A reference is always a specific version of an implementation: its
latest stable release (a `vN.M.P` tag, prereleases aside) whose pointer
declares the tehas-standard version. Apps version themselves by Semantic
Versioning, and a release may bump the standard independently of what its
own number means. The scan of an implementation's releases runs newest
first and stops at the latest that declares each standard version it
meets; older releases are never re-verified. The numbers are the app's
own and say nothing about the standard: if release `v13.3.7` declares
`v2`, it is the reference for `v2`; if `v13.3.8` declares `v3`, it is
the one for `v3`, not `v13.3.7`.

For a living line the reference is per line: the latest release that
declares the line or any of its stamps (`v3`, `v3.0`, `v3.1`) is the
reference for every stamp of it, and a stamp's round runs it by the
script of the commit being stamped.

The stamp and the label are two facts, not one. A date tag is a hard
timestamped snapshot of the standard, made whatever the references say:
anyone may follow a stamped version at their own risk, and know that
without a clean round there is no reference to rely on. Conformant is a
label a version earns from the round, never from the stamp.

The stamping round checks this repository first: a clean tree, the
version's row here, its entry in the changelog, `scripts/check.py` and
the tools' tests. Then it runs the round - each `--repo`'s reference for
the version, its release tree taken into a temporary worktree and run by
that version's canonical architecture script (at HEAD while the version
is a draft) - and the verdict joins the tag's note after the changelog
entry, so the stamp itself says whether it was stamped verified or
stamped unverified. The stamp stands either way; `--dry-run` reads and
reports without stamping. The standing verdict lives in the Status
column of the version's row above: `stamped, not verified` until a
clean round names it.

An implementation whose reference does not hold is not conformant and can
never be labelled conformant; the standard is not loosened for it: the
implementation takes a minor or patch release of its own up to the
version, and the conformant label follows the clean round. Nothing
verifies by itself: there is no nightly round and no standing label. An
implementation in use may drift from the standard over time, and a
drifted release simply never becomes a reference; drift shows up when a
round runs, which names the repository and the check that failed.

## Standards and software versions are independent

The versions of tehas-standard and the versions of the parts that follow
it never imply each other. This holds for every standard a version holds:
coding, architecture, contracts, plugins, patterns and the repository
conventions.

- A part names the tehas-standard version it follows in its pointer
  (`.tehas/tehas.toml`; `tehas.toml` at the root before v2.1), never in
  its own version number.
- A part may move to a new standard version in any of its releases, major,
  minor or patch, and is expected to: a minor of the standard is a small
  pull request, a major is planned from the diff of two directories. The
  part's release notes say when it moved.
- **Two pointer shapes.** `version = "v3.1"` names a stamp and is
  frozen. `version = "v3"` names a line and follows its head, the
  latest stamp that passed its round; every run records the stamp the
  line resolved to, so a conformance claim always names a stamp.
  Nothing rolls across a major: a line pointer names its line, and
  v3 to v4 stays the deliberate pointer edit.
- Where a standard's major asks for a change the part's own contract allows
  only in its next major (removing a public name), the part moves when its
  contract allows, and its `docs/architecture.md` records the departure
  until then.
- A plugin host names the standard version whose plugin standard it meets;
  its plugins follow the manifest number that goes with it.
- **Adopted versions only go up.** A part never writes a lower version in
  `tehas.toml` than the one it has adopted: no downgrade, not
  for a release branch, not to get past a failing check. A check it can't
  meet yet is held at a ratchet with a written `why`, not escaped by going
  down.
- **Removals only go forward, and only in a major.** A rule, a check, a
  pattern, a guarantee or a row of the contracts catalogue leaves a
  standard only in a new major; every earlier directory keeps it as it
  was.
  On the part's side the same holds: a check leaves `architecture.toml`
  only because the standard version the part moves up to dropped it, and
  deleting `tehas.toml` is a downgrade, refused like one.
- A new standard version never changes what an old directory says, so a
  part that stays on `v2` keeps meeting `v2`.

## The versions

| Version | Coding standard | Architecture standard | Plugin standard | Contracts | Patterns | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `v1` | the code as it was, no definition | none | none | none | none | the default for a repository with no pointer |
| `v2` | [v2/coding.md](v2/coding.md): R1 to R10, the architecture test, review and grading | [v2/architecture.md](v2/architecture.md): A1 to A6 | none: plugins are off in every release that follows v2 | [v2/contracts.md](v2/contracts.md): C1 to C9 | [v2/patterns.md](v2/patterns.md) | tag `2026-11-26`; conformant: the three references hold (round `2026-12-03`) |
| `v2.1` | [v2.1/coding.md](v2.1/coding.md): v2's rules; the `.tehas/` layout, the check libraries ([v2.1/checks/](v2.1/checks/rust.toml)) and their pin | [v2.1/architecture.md](v2.1/architecture.md): A1 to A6 | none | [v2.1/contracts.md](v2.1/contracts.md): C1 to C9 | [v2.1/patterns.md](v2.1/patterns.md) | tag `2026-11-30`; adds no rule or required check, so a part at v2 keeps every count; stamped, not verified: no released reference declares it yet |
| `v3` (the line; stamps `v3.0` and up) | [v3/coding.md](v3/coding.md): v2's rules and v2.1's, plus R11 to R15; the `.tehas/` layout, the check libraries ([v3/checks/](v3/checks/rust.toml)) and their pin | [v3/architecture.md](v3/architecture.md): A1 to A7 | [v3/plugins.md](v3/plugins.md): manifest `"plugin": 2` | [v3/contracts.md](v3/contracts.md): C1 to C9 and the catalogue | [v3/patterns.md](v3/patterns.md): v2's plus plugins and front ends | draft |

**Which host meets which version.** A plugin host names the tehas-standard
version whose plugin standard it meets, and the manifest number that goes
with it. A host runs one manifest number at a time; when it moves to a new
one, its own contract says in which of its releases.
