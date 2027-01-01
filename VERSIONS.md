# Versions

A version of tehas-standard is the standard's own and says nothing
about any product's. The standard defines structure, not function or
order: tehas 2.2 may follow std4, and a new standard
makes no product release. From std4 a major is named `stdN` so the two
are never mixed up (README.md).

tehas-standard is versioned as a whole, in lines. A version has a
number, `v2.1`, `v3`, `v3.2`, `std4`, `std4.1`: a major is a line, a minor is a step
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
In a living line a stamp is a date tag, `2026-12-05` (`.2` and up for a
further one the same day), made whenever a version is named: its
subject names the version and its note says whether the references
held. A repository that writes the line, `version = "v3"`, follows it:
each run resolves the latest stamp. One that adds `stamp` is frozen
there (owner, 2026-12-05).

The numbers are not semantic versions. (A part's own releases are: its
external API follows Semantic Versioning, and it records its surface for
each minor release, [v3/contracts.md](v3/contracts.md) C3.)

- **A major** (`std5`) is the breaking move: it removes a rule, a check or
  a guarantee, changes what a rule requires, or reworks so much that the
  line may look nothing like the one before (std5 need not resemble std4).
  From std4 a major is named `stdN`, never `vN`, so a version of the
  standard is never read as a product's release (`v2.2.0`). The majors
  before it keep their names, `v1`, `v2` and `v3`; a pointer may write
  `std2` or `std3` for the same lines, and the tools read them as `v2`
  and `v3`.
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
may hold exactly what an earlier one held: if `std4` undoes `v3`, it
holds A, B, C and D again, like `v2`, and it is still `std4`, with a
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
`v2.1/` carried forward whole and then removed from main, and from
there it lives as a living line does: its stamps are date tags naming
`v2.1`, then `v2.2` and up, beside the history that named v2.1 first,
and its head is `v2`. The frozen `v2` is the tree of the tag
`2026-11-26`, not main's `v2/`. A pointer at `version = "v2"` with no
stamp keeps meaning that frozen `v2`, so v2 is never followed; one with
a stamp (`stamp = "<date tag>"`) is frozen at that stamp of the line.
`version = "v2.1"` is read from `v2.1/` wherever a tree holds it, as the
tag `2026-11-30` does.

**Living lines (from `v3`).** A major is one directory that lives on
main: `v3/` holds the v3 line, v3.0, v3.1, v3.2 and up. It holds
every standard of the line, complete: `v3/coding.md`,
`v3/architecture.md`, `v3/contracts.md`, `v3/plugins.md`,
`v3/repository.md`, `v3/patterns.md`, `v3/architecture-script.md`. The
directory is the standard's current text and technically always valid;
editing it is how the next version is written. A minor is a change to
the line's directory plus a stamp, and the change lands through a pull
request like anything else, so the review shows the change, not a
copy. A major is clearly separate: `std4/` is made once, complete,
planned from the diff of the line before, and then lives its own way.

- **A stamp is a date.** A stamp is the date tag `scripts/tag.py`
  makes when it names a version: the whole frozen statement of that
  version, the `v3/` directory of that tree. Its subject names the
  version (`tehas-standard v3.2`), and its note says whether the round
  was clean. It MAY stand unverified, so implementations can release at
  it. A stamp never moves; a correction is the next minor. v3's first
  two stamps were named tags, `v3.0` and `v3.1`; on 2026-12-05 they were
  replaced by their date tags and removed, and no named stamp is made.
- **Verification is the note.** A clean round says conformant in the
  stamp's note. A later clean round for a stamp that was not verified
  adds a date tag on the same commit that says so.
- **The head is the line's current word.** The bare `vN` names no
  version: it is the line's head, at the latest stamp. It moves with
  every stamp, and only forward.
- **Reading and following are two acts.** Reading the standard is
  reading main. Following the line is `version = "v3"`: each run of the
  architecture test resolves the head, prints the stamp, and reads that
  stamp's check libraries. `stamp = "<date tag>"` beside it freezes the
  repository at that stamp, with its libraries vendored and pinned.
- **`coding.md` is the line's root.** It names the other files valid
  with the line, so a pointer leads through the stamp's tree to
  `v3/coding.md` and that file to everything else.
- **Moving between lines is a diff of two directories.** A repository
  moving from `v3` to `std4` reads `diff -r v3 std4`, and each file's
  "Changes from" section, and plans its refactoring from that. Within
  a line the plan is the diff between stamps, `git diff
  2026-12-05.5 2026-12-05.6 -- v3/`. Both stay readable for as long as any repository is at the
  older one.

**The v3 line's first steps.** v3's first stamps were the named tags
`v3.0` and `v3.1`, made unverified on 2026-12-04: no reference declares
v3 yet. On 2026-12-05 each got its date tag on its own commit, v3.0
`2026-12-05` and v3.1 `2026-12-05.2`, the named tags were removed, and
v3.2 was stamped `2026-12-05.3`, v3.3 `2026-12-05.5`, v3.4
`2026-12-05.6`, and v3.5 `2026-12-06.3` with the head `v3` on it. A
part writes `version = "v3"` and follows the line. v3 is closed at
v3.5 (owner, 2026-12-06): `v3/` stays as at that stamp, and what comes
next goes to std4. The references (the factory, the industry, the
obeya) move to std4 now, in the factory's and the industry's 2.1 and the
obeya's 2.0, during the alphas (owner, 2026-12-07).

[CHANGELOG.md](CHANGELOG.md) says what each tag changed.

## Tags

Every version tag is annotated, names the version in its subject
("tehas-standard v3.2") and carries the version's CHANGELOG.md entry in
its body.

- **Living lines (from v3).** The stamp is a date tag in UTC
  (`2026-12-05`, then `.2`, `.3` for further ones the same day), made
  whatever the round says; its note carries the verdict, `NOT
  VERIFIED` when the round failed. The head `vN` moves onto it, its
  subject reading "tehas-standard v3 head at 2026-12-05". A later clean
  round for a stamp that was not verified adds a date tag on the same
  commit. No named stamp is kept: `v3.0` and `v3.1` were removed on
  2026-12-05, their date tags `2026-12-05` and `2026-12-05.2` stand.
- **Frozen history (v1, v2, v2.1).** The date tag alone is the stamp,
  made as it was: `2026-11-26` and `2026-11-30` stay as they are.

`scripts/tag.py` composes the note from the entry it already requires
before stamping, and moves the line's head onto the new stamp. A stamp
never moves; the head is the only moving tag, and only forward. Tag the
commit whose tree holds the complete version directory (frozen) or the
complete line directory (living).

`scripts/check.py` keeps the two guarantees apart. For frozen history
it reads each date tag, finds the version directories in its tree and
refuses any change to them since. For a living line the stamps are the
fixed things and main is not: each stamp's tree holds the line's
directory, no named stamp `vN.M` exists, the head sits at the
line's latest stamp, and the line's directory on main is complete and
always valid; nothing ties main to a stamp.
It also reads each living stamp's note against the table of "The
versions": the row names the stamp, and the first sentence that names it
says "not verified" exactly when the note says NOT VERIFIED. It reads
the other way too, for the lines from v3: each date such a row writes as
code is a date tag stamping a version of that line, so a stamp that was
removed is named. Until the
pull request that records a new stamp lands, it names that stamp, so
that pull request is the next to land after a stamp.

The standard is universal: nothing in it belongs to one program. Which
repositories stand as evidence that a version holds is each owner's own
choice. For tehas they are its three implementations - the factory, the
industry and the obeya - the standard's references, and `scripts/tag.py`
runs the rounds: `tag.py verify --repo ROLE=DIR ...` prints each
reference's verdict without stamping, and `tag.py <version> --repo
ROLE=DIR ...` stamps the version and records the round's verdict in the
stamp's note. The roles are `factory`, `industry` and `obeya`, each
given once and each a repository of its own. A round is clean only when
all three are given and each holds; a round with a role missing is NOT
VERIFIED. The note has one line for each role, by its role name.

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
declares the line or any of its versions (`v3`, `v3.0`, `v3.1`, ...) is the reference for every stamp of it, and a stamp's round runs
it by the script of the commit being stamped.

The stamp and the label are two facts, not one. In a living line the
stamp is a hard snapshot of the standard, made whatever the references
say: followers take it at their next run, and its note says whether a
reference held. The label is conformant, earned from a clean round and
written in the note, never from the stamp. In frozen history the date
tag was made whatever the references said, and the row says the
verdict.

The stamping round checks this repository first: a clean tree, the
version's row here, its entry in the changelog, `scripts/check.py` and
the tools' and scripts' tests. Then it runs the round - each role's reference for
the version, its release tree taken into a temporary worktree and run by
that version's canonical architecture script (at HEAD while the version
is a draft) - and the verdict joins the tag's note after the changelog
entry, so the stamp itself says whether it was verified. The stamp
stands either way, and the head moves onto it. `--dry-run`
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
- **Two pointer shapes.** `version = "v3"` names the line and follows
  it: each run resolves the latest stamp and prints it, so a run always
  names the stamp it checked against. `stamp = "<date tag>"` beside it
  freezes the part at that stamp. Nothing rolls across a major: a line pointer names its line,
  and v3 to std4 stays the deliberate pointer edit.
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
| `v2.1` | [v2.1/coding.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/coding.md): v2's rules; the `.tehas/` layout, the check libraries ([v2.1/checks/](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/checks/rust.toml)) and their pin | [v2.1/architecture.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/architecture.md): A1 to A6 | none | [v2.1/contracts.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/contracts.md): C1 to C9 | [v2.1/patterns.md](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/patterns.md) | tag `2026-11-30` (history; `v2.1/` is no longer on main, the tag's tree holds it); adds no rule or required check, so a part at v2 keeps every count; stamped, not verified: no released reference declares it yet. The first stamp of the living v2 line is `2026-12-05.4` (a56b38e), verified: the three references hold at v2; the head `v2` sits there |
| `v3` (the line; stamps `v3.0` and up) | [v3/coding.md](v3/coding.md): v2's rules and v2.1's, plus R11 to R16; the `.tehas/` layout, the check libraries ([v3/checks/](v3/checks/rust.toml)) and their pin | [v3/architecture.md](v3/architecture.md): A1 to A8 | [v3/plugins.md](v3/plugins.md): manifest `"plugin": 2` | [v3/contracts.md](v3/contracts.md): C1 to C11 and the catalogue | [v3/patterns.md](v3/patterns.md): v2's plus plugins and front ends | `v3.0` stamped `2026-12-05` and `v3.1` `2026-12-05.2` (first named 2026-12-04, those tags removed), not verified: no released reference declares v3 yet. `v3.2` stamped `2026-12-05.3`, not verified: C2 and A2 allow one source in either direction; a part writes `version = "v3"` and follows the line, or freezes with `stamp`. `v3.3` stamped `2026-12-05.5`, not verified: no released reference declares v3 yet; A8, one task for each program; C10, one command line; plugin terms for both installations and a host checklist; R16, front ends: existing code first, native features always, Modern Web Guidance 1.x. `v3.4` stamped `2026-12-05.6`, not verified: no released reference declares v3 yet; C11, a flag for every feature. `v3.5` stamped `2026-12-06.3`, not verified: no released reference declares v3 yet; C11's items 2 and 3 are SHOULD until `tehas-flags` publishes its packages. The head `v3` sits at `2026-12-06.3`. v3 is closed at v3.5: it takes no addition, and a rule or a fix goes to std4, which holds all of v3.5 from std4.0 (owner, 2026-12-06) |
| `std4` (the line; stamps `std4.0` and up) | [std4/coding.md](std4/coding.md): v3.5's rules, with R13's property tests | [std4/architecture.md](std4/architecture.md): A1 to A8 | [std4/plugins.md](std4/plugins.md): manifest `"plugin": 2` | [std4/contracts.md](std4/contracts.md): C1 to C11 and the catalogue | [std4/patterns.md](std4/patterns.md): v3's plus property-based testing | `std4.0` stamped `2026-12-06`, not verified: no released reference declares std4 yet; the Rust proofs and the property tests at their larger number before a release candidate as well as a final; decisions with weight made in proved Rust, asked in review. The first major named `stdN`; its script refuses `v4` naming `std4`. `std4.1` stamped `2026-12-06.2`, not verified: no released reference declares std4 yet; wording and definitions only: the standard defines structure, not function or order, and its version is not a part's. `std4.2` stamped `2026-12-07`, not verified: no released reference declares std4 yet; a page names its Diátaxis kind; dated records keep their paths and a status line from a fixed set. `std4.3` stamped `2026-12-08`, not verified: no released reference declares std4 yet; R12 names the four languages and the work of each. `std4.4` stamped `2026-12-11`, not verified: no released reference declares std4 yet; embedded annex plugins, blessed with the annex from the set a vouching party vouches for; prototypes belong to the UI plugin, kept in step with the build by a sync check. Skill files: Agent Skills folders under `skills/`, scripts in Python or Shell in blessed plugins only, an annex's skills in its embedded plugin. The vouched set's `annex_release`, the `<major>.<minor>` of the annex's tag, as the industry writes it; §11 is out of draft. `std4.5` stamped `2026-12-28`, not verified: the upstream protocol at version 2 as a private seam (contracts) and an adapter plugin's credential port (plugins.md §2a), on main since 2026-12-16. The head `std4` sits at `2026-12-28`. A part writes `version = "std4"` and follows the line, or freezes with `stamp` |
| `std5` (the line; stamps `std5.0` and up) | [std5/coding.md](std5/coding.md): std4's rules, R1 to R16, with the front ends' models pure through every import and their property tests (R13), plugin views drawn only in render files (R11) | [std5/architecture.md](std5/architecture.md): A1 to A11, A9 to A11 the confinement rules | [std5/plugins.md](std5/plugins.md): manifest `"plugin": 2` | [std5/contracts.md](std5/contracts.md): C1 to C16, C12 moving a feature between parts, C13 transports, C14 to C16 names, settling an API and majors | [std5/patterns.md](std5/patterns.md) | `std5.0` stamped `2026-12-14`, not verified: no released reference declares std5 yet; the line the 2.2 work follows (owner, 2026-12-13); the architecture script requires `kit-dom-outside-render`, `model-imports` and `model-property-test` where they apply; generated files and jigs (repository.md §10), the standard's jigs in `std5/jigs/` served as the check libraries are, `program.toml` naming tehas-jig 0.4.0. `std5.1` stamped `2026-12-14.2`, not verified: `model-property-test` counted by the script's `js-property-test`. `std5.2` stamped `2026-12-14.3`, not verified: fast-check by a vendored copy or wrapper. `std5.3` stamped `2026-12-19`, not verified: a new name follows its API, an API settles in the alphas and a major adds no feature (contracts.md C14 to C16); the stages of a release, from pre-alpha to final (repository.md §7); trust levels for our own plugins, which set how much testing a release needs; one shape for release notes, held by `tools/release_notes.py`; one name and one shape for release files (repository.md §7); an annex's program tarball with its top folder of the release's name, the requires file and the trusted comment named for the repository (plugins.md §11a); the packer `tools/annex_package.py` holds the shape and refuses what breaks it, its laws in `tools/annex_package_test.py` (tehas-app/tehas-standard#142). `std5.4` stamped `2026-12-20`, not verified: only an unfinished feature has a flag, with the new state `experimental` (contracts.md C11; a MUST turned around in a minor, allowed once by the owner), as `tehas-flags` v0.1.0 has it. `std5.5` stamped `2026-12-26`, not verified: the check `github-rest` counts `--json` only as an argument of `gh`, a difference in its count a warning until 2027-01-04; `tools/annex_package.py` refuses a program for another machine and an option given twice. `std5.6` stamped `2026-12-26.2`, not verified: an annex's package may carry several programs, and a vouching party refuses a requires file that names what it does not know (plugins.md §11a); an annex's release may be signed at home by its owner (plugins.md §11a); the schema of an answer should allow fields it does not name (contracts.md C5); the tests that a repository vendors pass there again; `tools/api_changes.py` reads `api/openapi.yaml` too, and ends with 2 when the changes could not be judged (contracts.md C3). `std5.7` stamped `2026-12-27`, not verified: `tools/api_changes.py` compares every word of a schema file (contracts.md C3); a follower's vendored files are compared with the stamp they were synced from, `[checks] synced` (repository.md 1.3). `std5.8` stamped `2026-12-27.2`, not verified: the upstream protocol and the credential port from std4 (contracts.md, plugins.md §2a); A7 names the program that serves pages; a proof's result from a store of earlier results and the name of a proof receipt (repository.md §7); a part named without an article (repository.md §2.4); `tools/dot_tehas.py` writes only plain paths; wording that spoke for an earlier line. `std5.9` stamped `2026-12-28.2`, not verified: the drafts for std6 under `proposals/` and the tools that try them (`tools/ui_plugin.py`, its hostile documents), and the feature jig's `why` worded as the rule has it; no rule of std5 changes. `std5.10` stamped `2026-12-29`, not verified: a fix names its cause and the module it was fixed in, carries a test that fails without it, and its review looks for the same defect in code built the same way (repository.md §8). The head `std5` sits at `2026-12-29`. A part writes `version = "std5"` and follows the line, or freezes with `stamp` |
| `std6` (the line; stamps `std6.0` and up) | [std6/coding.md](std6/coding.md): std5's rules, with Modern Web Guidance a MUST (R16), R5's width counting what crosses an interface, and R17 to R19: one authority for each changing fact, an operation states its contract, fail fast on a broken invariant | [std6/architecture.md](std6/architecture.md): A1 to A11, A7 rewritten: annexes bring components, plugins bring HTML, data, framed components or apps | [std6/plugins.md](std6/plugins.md): manifest `"plugin": 3`, with the view standard [std6/views.md](std6/views.md) | [std6/contracts.md](std6/contracts.md): C1 to C16 | [std6/patterns.md](std6/patterns.md) | `std6.0` stamped `2027-01-01`, not verified: no released reference declares std6 yet; the architecture script knows the line `std6` and files a check under R1 to R19, and requires the same checks as std5. It changes two subjects, how a view gets onto a page and who owns what a program holds while it runs ([std6/coding.md](std6/coding.md) §10, §11). `std6.1` stamped `2027-01-01.2`, not verified: the CI run on a pull request is its gate, as std5.12 has it (repository.md §8, §5); [std6/architecture-script.md](std6/architecture-script.md) says that std6 adds no mechanical check, and the script's tests cover a check under R18, a minor of std6 and a move back to std5. The head `std6` sits at `2027-01-01.2`. A part writes `version = "std6"` and follows the line, or freezes with `stamp` |

**Which host meets which version.** A plugin host names the tehas-standard
version whose plugin standard it meets, and the manifest number that goes
with it. A host runs one manifest number at a time; when it moves to a new
one, its own contract says in which of its releases.
