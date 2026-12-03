# Versions

tehas-standard is tagged as a whole. A version has a number, `v1`, `v2`,
`v2.1`, `v2.2`, `v3`, and so on: the directory that holds it and the
pointer value a repository writes carry that name. Its git tag is the day
it is tagged: `2026-11-26`, `2026-11-30`. A second version tagged the
same day takes `.2`, a third `.3`: `2026-12-03`, `2026-12-03.2`. One tag
holds the coding standard of that version and the architecture, contract
and plugin standards, the patterns they rest on and the repository
conventions valid with it. The standards are not versioned apart.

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

Every version is a step forward from the one before, and a repository
takes each step on purpose by raising its pointer. Within a line nothing
leaves; removals open a new major. For example:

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

## Every version is a directory of its own

Each version is one directory: `v2/`, `v3/`, and for a minor `v3.1/`. It
holds every standard of that version, complete: `v3/coding.md`,
`v3/architecture.md`, `v3/contracts.md`, `v3/plugins.md`,
`v3/repository.md`, `v3/patterns.md`, `v3/architecture-script.md`. A
directory is never edited once its version is tagged. A correction is a new
version in a new directory; git history is not how a version is found.

- **A minor is a full copy.** `v3.1/` copies all of `v3/` and changes what
  it corrects, so a reader at `v3.1` needs no other directory.
- **`coding.md` is the version's root.** It names the other files valid with
  it, so the pointer `v3.1` leads to `v3.1/coding.md`, and that file to
  everything else.
- **Moving between versions is a diff of two directories.** A repository
  moving from `v2` to `v3` reads `diff -r v2 v3`, and each file's "Changes
  from" section, and plans its refactoring from that. Both stay side by
  side for as long as any repository is at the older one.

[CHANGELOG.md](CHANGELOG.md) says what each tag changed.

## Tags

A version's tag is its tag date, in UTC: the version tagged on
2026-12-03 is tagged `2026-12-03`, and when two versions are tagged the
same day the second takes `.2` and the third `.3`. The tag is annotated
and its message names the version it freezes ("tehas-standard v3.1"):
that name is the only thing tying the date to the version, the way the
number orders the versions and the directory holds them. The body of the
note carries the version's CHANGELOG.md entry, the changes between the
stamped standards: what the release moves, which may cover several
standards at once (a v3.1 may change coding, contracts and patterns
together). `scripts/tag.py` composes the note from the entry it already
requires before tagging. Tag the commit
whose tree holds the complete version directory. `scripts/check.py`
reads each date tag, finds the version directories in its tree and
refuses any change to them since.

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
| `v3` | [v3/coding.md](v3/coding.md): v2's rules and v2.1's, plus R11 to R15; the `.tehas/` layout, the check libraries ([v3/checks/](v3/checks/rust.toml)) and their pin | [v3/architecture.md](v3/architecture.md): A1 to A7 | [v3/plugins.md](v3/plugins.md): manifest `"plugin": 2` | [v3/contracts.md](v3/contracts.md): C1 to C9 and the catalogue | [v3/patterns.md](v3/patterns.md): v2's plus plugins and front ends | draft |

**Which host meets which version.** A plugin host names the tehas-standard
version whose plugin standard it meets, and the manifest number that goes
with it. A host runs one manifest number at a time; when it moves to a new
one, its own contract says in which of its releases.
