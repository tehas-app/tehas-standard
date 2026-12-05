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
with `v3`, and v3's first stamp is `v3.0`). One frozen line turns
living: `v2` lives from its stamp `v2.1` (the proposal's §9), and its
history stays as it was.
In a living line a stamp is the named tag, `v3.1`: the version, a
frozen snapshot, which may stand unverified. Verification adds the
date tag, `2026-12-04` (`.2` and up for a further one the same day), on
the stamp's commit, and only a clean round makes one: a date tag on a
living line always means "verified on that date".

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

**Frozen history (`v1`, `v2`, `v2.1`).** Each version was one
directory: `v2/` and, for its minor, `v2.1/`. It held every standard
of that version, complete: `v2.1/coding.md`, `v2.1/architecture.md`,
`v2.1/contracts.md`, `v2.1/patterns.md` and its check library. A
tagged directory is never edited; the tag's tree keeps it. A correction is a new version in a
new directory, copied whole; git history is not how a version is
found. The date tags `2026-11-26` and `2026-11-30` are frozen history
and the living rule does not reach back to them: the frozen `v2` is the
tree of `2026-11-26`, the frozen `v2.1` the `v2.1/` directory in the
tree of `2026-11-30` ([its coding.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/coding.md)).
`v2.1/` left main on 2026-12-05 (the owner's call): its text lives on
in `v2/`, and its tag keeps it byte for byte.

**`v2`, turned living at `v2.1`.** `v2/` took v2.1's text, the frozen
`v2.1/` carried forward whole and then removed from main, and from there it lives as a living line
does: its stamps are `v2.1` (a new named tag on a later commit, beside
the history that named v2.1 first), then `v2.2` and up, and its head is
`v2`, at the latest stamp with a date tag. The frozen `v2` is the tree of the tag `2026-11-26`, not main's
`v2/`. A pointer at `version = "v2"` that records no stamp keeps meaning
that frozen `v2`; one that records a stamp (`stamp = "v2.1"`) follows the
line. `version = "v2.1"` is read from `v2.1/` wherever a tree holds it,
as the tag `2026-11-30` does.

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

- **A stamp is the version.** The named tag `v3.1` is the whole frozen
  statement of `v3.1`: the `v3/` directory of that tree. It MAY exist
  unverified, so implementations can release at it. A stamp never
  moves; a correction is the next minor. The first stamp of a line is
  `vN.0`.
- **The date tag is the verification.** A clean round adds the date
  tag on the stamp's commit, the same round or a later one. A failing
  round makes no date tag and moves nothing.
- **The head is the line's current word.** The bare `vN` names no
  version: it is the line's head, at the latest stamp that has a date
  tag. It only moves forward, and only when a clean round adds a date
  tag.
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

**The v3 line's first steps.** v3's first stamp is the named tag
`v3.0`, made unverified: no reference declares v3 yet. The references
then release at `version = "v3.0"`. A clean round on `v3.0`
(`scripts/tag.py v3.0` again) adds its date tag and makes the head `v3`
there. Until then there is no head to follow: a part that takes v3
pins `version = "v3.0"`, and from the head on it may write
`version = "v3"` and follow it.

[CHANGELOG.md](CHANGELOG.md) says what each tag changed.

## Tags

Every version tag is annotated, names the version in its subject
("tehas-standard v3.1") and carries the version's CHANGELOG.md entry in
its body.

- **Living lines (from v3).** The named tag, `v3.1`, is the stamp: it
  gives the where, and resolution reads it. It is made whatever the
  round says, and its note carries the verdict, `NOT VERIFIED` when the
  round failed. The date tag, in UTC (`2026-12-04`, then `.2`, `.3` for
  further ones the same day), is made only by a clean round, on the
  stamp's commit; it tells when the version was verified. A later
  clean round on an existing stamp adds its date tag then.
- **Frozen history (v1, v2, v2.1).** The date tag alone is the stamp,
  made as it was: `2026-11-26` and `2026-11-30` stay as they are.

`scripts/tag.py` composes the note from the entry it already requires
before stamping. When the round is clean it adds the date tag and
fast-forwards the line's head onto the stamp. A stamp never moves; the
head is the only moving tag, and only forward. Tag the commit whose
tree holds the complete version directory (frozen) or the complete line
directory (living).

`scripts/check.py` keeps the two guarantees apart. For frozen history
it reads each date tag, finds the version directories in its tree and
refuses any change to them since. For a living line the stamps are the
fixed things and main is not: each date tag shares its commit with a
named stamp, the head sits at the line's latest stamp that has a date
tag, and the line's directory on main is complete and always valid;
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
script of the commit being named, or of the named tag when it
exists already.

The stamp and the label are two facts, not one. In a living line the
named tag is a hard snapshot of the standard, made whatever the
references say: anyone may follow it at their own risk, and know that
without a date tag there is no reference to rely on. The date tag is
the label: conformant, earned from a clean round, never from the stamp.
In frozen history the date tag was made whatever the references said,
and the row says the verdict.

The stamping round checks this repository first: a clean tree, the
version's row here, its entry in the changelog, `scripts/check.py` and
the tools' tests. Then it runs the round - each `--repo`'s reference for
the version, its release tree taken into a temporary worktree and run by
that version's canonical architecture script (at HEAD while the version
is a draft) - and the verdict joins the tag's note after the changelog
entry, so the stamp itself says whether it was verified. The named
tag stands either way; a clean round adds the date tag and moves the
head, a failing one makes no date tag and moves nothing. `--dry-run`
reads and reports without stamping. The Status column of the version's
row above says the standing verdict. A tag freezes the commit before
the one that records it, so inside a tag's own tree its row still reads
"(draft)"; the row on main and the tag's note say what the tag is.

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
  frozen. `version = "v3"` names a line and follows its head (from
  `v2.1`, `version = "v2"` with a recorded stamp does the same), the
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
| `v2` | the tag `2026-11-26`'s `v2/coding.md`: R1 to R10, the architecture test, review and grading; main's [v2/](v2/coding.md) is the line, living from `v2.1` | [v2/architecture.md](v2/architecture.md): A1 to A6 | none: plugins are off in every release that follows v2 | [v2/contracts.md](v2/contracts.md): C1 to C9 | [v2/patterns.md](v2/patterns.md) | tag `2026-11-26`; conformant: the three references hold (round `2026-12-03`) |
| `v2.1` | [v2.1/coding.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/coding.md): v2's rules; the `.tehas/` layout, the check libraries ([v2.1/checks/](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/checks/rust.toml)) and their pin | [v2.1/architecture.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/architecture.md): A1 to A6 | none | [v2.1/contracts.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/contracts.md): C1 to C9 | [v2.1/patterns.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/patterns.md) | tag `2026-11-30` (history; `v2.1/` is no longer on main, the tag's tree holds it); adds no rule or required check, so a part at v2 keeps every count; stamped, not verified: no released reference declares it yet. The first stamp of the living v2 line, the named tag `v2.1` on a later commit, is made by `scripts/tag.py v2.1` |
| `v3` (the line; stamps `v3.0` and up) | [v3/coding.md](v3/coding.md): v2's rules and v2.1's, plus R11 to R15; the `.tehas/` layout, the check libraries ([v3/checks/](v3/checks/rust.toml)) and their pin | [v3/architecture.md](v3/architecture.md): A1 to A7 | [v3/plugins.md](v3/plugins.md): manifest `"plugin": 2` | [v3/contracts.md](v3/contracts.md): C1 to C9 and the catalogue | [v3/patterns.md](v3/patterns.md): v2's plus plugins and front ends | `v3.0` named 2026-12-04, not verified: no released reference declares v3 yet, so it has no date tag and the line no head. `v3.1` named 2026-12-04, not verified: the tools read a base at the v3 draft's form. `v3.2` (draft): C2 and A2 allow one source in either direction |

**Which host meets which version.** A plugin host names the tehas-standard
version whose plugin standard it meets, and the manifest number that goes
with it. A host runs one manifest number at a time; when it moves to a new
one, its own contract says in which of its releases.
