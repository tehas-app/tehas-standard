# Proposal: the living line

Status: draft proposal of 2026-12-03. It is not standard text and
changes nothing. It describes the scheme proposed for tehas-standard
from v3, from the owner's direction of 2026-12-03 and the call of
2026-12-04 (§8). While it is open,
lanes cite it as pending, not as a rule.

## 1. The problem it solves

- **A minor as a full copy is hand-carried work, and hand-carried work
  slips.** The v3 draft lost v2.1's wording, and the repair (merged
  2026-12-03) was re-stating what v2.1 had said. A dropped file in a
  copy reads as a missing paragraph only because the copy was meant to
  be whole.
- **The copy tax is paid on every correction.** A typo fix at a stamped
  minor costs a whole copied directory.
- **The review diff shows the copy, not the change.**
- **The freeze happens twice.** Since the stamping change, a stamp is a
  hard timestamped snapshot whose note carries the changelog entry and
  the round's verdict. Once the stamp is the complete frozen statement,
  a per-minor directory freezes the same thing again.

## 2. The scheme

Within a major line the directory lives; across majors the lines are
separate.

- **A major line is one directory.** `v3/` holds the v3 line: `v3`,
  `v3.1`, `v3.2` and up. The directory on main is the line's living
  text: what the standard says today, and technically always valid. It
  may run ahead of its last stamp while the next version is written.
  Reading the standard is reading main; following the line with a
  pointer pins verified stamps (§2's head, §5's rules).
- **A minor is a change plus a stamp.** The change edits the line's
  directory on main. The stamp is an annotated tag named for the
  version, `v3.2`, whose subject names the version and whose body
  carries the version's changelog entry and the round's verdict, as any
  stamp does today.
- **Versions are explicit, and so is following a line.** A pointer names
  one of two things: a stamp, `version = "v3.2"`, fixed forever; or the
  line, `version = "v3"`, meaning the line's verified head. A line
  pointer resolves to one concrete stamp at run time and nothing else
  changes: the resolution is recorded wherever the run is recorded (the
  script prints `v3 resolved to v3.3`, the CI log holds it, a stamp's
  note lists references as resolved, not as declared). Nothing is ever
  verified against "v3": only against a named stamp whose verdict is
  recorded.
- **The first stamp of a line is `vN.0`.** `v3.0`, then `v3.1`, `v3.2`.
  The bare `vN` is not a version and never a stamp: it is the line's
  head, a tag that only ever fast-forwards from one stamp to the next
  stamp that passed its round. A stamp never moves; the head moves
  only forward, only onto a stamp, and only onto a clean one. Unstamped
  work on main, and a stamp whose round was not clean, advance nothing
  a follower sees: only a date-stamped stamp against a clean round of
  verified references is legit, and the head is where the round last
  said so.
- **Drift against the head is a failure, not a warning.** A part that
  points at the line MUST vendor what hashes to the line's head: when
  the head moves and the part has not synced, its architecture test
  fails with the head's name and the sync command, and passes when
  `dot_tehas sync` has run. A line pointer that tolerates a stale pin
  is a stale pin with a confident label.
- **The major boundary is the deliberate act.** Within a line a minor
  adds and refines only (the stamping rule of #63), so following a line
  can never take something away. Across a line removals and reworks
  live, so v3 to v4 is an explicit pointer edit plus the upgrade rule.
  Nothing rolls across a major.
- **Majors are clearly separate.** `v4/` is a new directory made once,
  complete, planned from the diff of the line before it, as a major is
  planned today. The new line then lives on its own: `v4`, `v4.1`, and
  so on. A major never continues an older line: v3 and v4 are two lines,
  and both stay true for the parts that pin them.
- **A line with no stamp yet is a draft.** It is not pinnable, and
  rounds run it at HEAD. That is v3's status today, unchanged.

## 3. What stays as it is

`v2/`, `v2.1/` and their date tags (`2026-11-26`, `2026-11-30`) are
frozen history. They stay on main and in the tags exactly as they are,
and parts that pin `v2` or `v2.1` resolve as they do now. The scheme
binds new lines and future stamps. Nothing about it is retroactive, and
the existing rule that tagged directories never change keeps its full
force over every directory made under the old scheme.
One exception was ruled later the same day, in §9: `v2/` turns living
from v2.1, forward only, and its tags stay as they are.

## 4. The tools resolve a version through its stamp

- **The architecture script** (`tools/architecture.py`). A version
  string is `vN` (the line) or `vN.M` (a stamp). Today the script keys
  a version by a directory of that name under the checkout it is given.
  Proposed: a stamp names its tag outright; a line resolves to its head
  tag, one read, no scan and no computing of which stamp is current.
  The script reads the version from the line's directory in the tree of
  the stamp it resolved or was named, prints the resolved stamp on every
  run, and refuses a line whose head does not exist or whose head is
  not at a stamp, and a stamp whose subject names another version.
  *Checked:* the script's own errors, and its test file.
- **`tools/dot_tehas.py`** (`migrate`, `sync`). Today it fetches the
  standard at a ref and copies `{version}/checks/...` and the pinned
  files from that tree. Proposed: it fetches at the named stamp and
  copies from the line's directory inside that tree, `v3/checks/...`
  for a stamp `v3.2`. The move and the sync stay deterministic, and the
  pin is written from the same tree, so a part's vendored files hash to
  their stamp. *Checked:* the tool's tests, and the pin check in review.
- **Hash-pinned tooling moves first.** The canonical script is vendored
  and pinned by sha256 (repository conventions §1.3), and the stamp
  resolution lives inside it, so the new script must be published before
  the first living minor can be pinned by anybody: the tooling, then one
  adopting line, then the fleet. Review checks that a pin was written
  from the stamp it names.
- **`scripts/tag.py`.** A stamp makes two tags on one commit: the date
  tag, under the rule unchanged (`.2` and up for a further stamp the
  same day), and the named tag. When the round was clean the same run
  fast-forwards the line's head onto that stamp; when it was not, the
  head stays. *Checked:* tag.py refuses to make a named tag that
  exists, and to move the head anywhere but forward onto a clean stamp;
  a stamp never moves, a correction is the next minor.

## 5. The freeze check moves from directories to stamps

Today `scripts/check.py` reads each date tag, finds the version
directories in its tree, and refuses any change to them since. For a
living line the same guarantee comes from the stamps:

- Every named stamp exists, is annotated, and its subject names exactly
  one version. *Checked:* check.py, the subject read it already has.
- A date tag on a living line shares its commit with a named stamp,
  and exists only for a stamp whose round was clean. *Checked:*
  check.py, the verdict in the notes.
- The line's directory on main is the living text: it is current and
  technically always valid, and nothing ties it to a stamp. Editing it
  is how the next version is written. What must hold there is
  completeness: `coding.md` is present and names files that are there.
  *Checked:* check.py, the line's directory on main.
- Once made, a stamp never changes: its named tag is fixed and its
  tree is whole. A later clean round may add its date tag. *Checked:*
  git's own tags, and check.py.
- The line's head tag sits at the line's latest stamp with a date tag:
  an unverified stamp advances nothing, and a follower's drift
  (the pin test in §2) is measured against the head. A follower reads
  the head, not the date tags: the head is the recorded answer, made
  when the round passed, of which stamp is current. The date tag tells
  the when, the note and the row tell the verdict, and the head is the
  where. *Checked:* check.py, the verdict in the stamp's note and the
  version's row.
- The date tag's message keeps naming the version it freezes. *Checked:*
  check.py, unchanged.

## 6. Tag names, and the links that need them

- **Names.** `vN.M` for every stamp, `M` from 0. A stamp name is unique
  and never moved. `vN` alone is the line's head: not a version, only
  the moving marker that fast-forwards onto clean stamps. The date tag
  tells the when; the stamp name gives the where; the head gives the
  line's current word.
- **Links.** The standard link an adopter's `AGENTS.md` writes is
  `tehas-standard/tree/<stamp>/<line directory>`: for `v3.2`,
  `.../tree/v3.2/v3`. A link names a stamp that exists, so no link can
  be written to a ref that does not. This closes the 404 symptom the
  link writer carries today (PR #67): a link written from a version
  whose tag must exist cannot dangle.
- **The bridge, a separate call.** Named tags for the already stamped
  versions, `v2` at the commit date tag `2026-11-26` holds and `v2.1`
  at the commit `2026-11-30` holds, heal the links already written to
  `tree/v2.1/v2.1`: history directories keep their own names inside
  their trees, so those links resolve whole. Creating them is an
  owner-side act outside this proposal.

## 7. The sentences this supersedes

Named so a reviewer sees exactly what moves:

- VERSIONS.md, "Every version is a directory of its own": its opening
  ("Each version is one directory: `v2/`, `v3/`, and for a minor
  `v3.1/`"), the bullet "**A minor is a full copy.**", and the bullet
  "Moving between versions is a diff of two directories". Between
  minors of one line the plan becomes the stamps' diff; planning a
  major keeps the directory diff.
- VERSIONS.md, "Even an undo is an upgrade": an undo becomes a new
  stamp of the same line; the changelog keeps the why.
- README.md, "Every version is a directory": "a minor such as `v3.1/`
  is a full copy with its corrections".
- AGENTS.md: "copy the latest directory whole to the new one" holds for
  majors only; for a minor the change lands in the live directory and a
  stamp follows. "Never edit a tagged version directory" keeps its full
  force over history.
- VERSIONS.md, before the version table: "Every version is a step
  forward from the one before, and a repository takes each step on
  purpose by raising its pointer", and the independence bullet "A part
  may move to a new standard version in any of its releases, major,
  minor or patch". A line pointer takes the minor step on its own, and
  the sync pull request is the record of it; the deliberate raise stays
  only for majors.
- The machinery named in §4 and §5: `scripts/check.py`
  (`tagged_directories`), `scripts/tag.py` (`new_tag`),
  `tools/architecture.py` (the version key), `tools/dot_tehas.py` (the
  copy paths).

## 8. The call, made

v3 has no stamp yet. On 2026-12-03 the owner first ruled that v3 is
stamped under the old scheme and the living line begins with v4. On
2026-12-04, before v3 was stamped, the owner revised the call: the
living line begins with v3, since v3 is expected to take minors, and
v3's first stamp is `v3.0`. `v2/` and `v2.1/` stay frozen history. The
tooling binds majors from v3, one constant per tool. The file keeps its
name, so links to it hold. §9 later turns `v2` living from `v2.1`.

The owner also ruled on 2026-12-04 what the two tags of a living line
mean. The named tag `vN.M` is the version, a frozen snapshot, and may
exist unverified, so implementations can release at it. The date tag
is made only by a clean round, so it always means verified on that
date. A failing round makes no date tag and moves nothing. A later
clean round on an existing stamp adds its date tag and moves the head
there; the head is the latest stamp with a date tag. For v3: the named
tag `v3.0` first, unverified; the references release at it; then the
clean round adds the date tag and the head `v3`. Frozen history keeps
its date tags as they were made.

## 9. v2.1 under v2, the call made

Should v2.1 live under `v2/`, as a stamp of a v2 line? Two ways were
put. Retroactive: make the `v2.1` stamp describe `v2/` as it stood on
2026-11-30, which means editing history or deleting `v2.1/`, both of
which the freeze forbids. Forward: carry v2.1's text into `v2/` on a new
commit and stamp `v2.1` there, beside the history. The call, put on
2026-12-03 and made by the owner on 2026-12-05, is the forward way:

- `v2/` takes v2.1's text and its check library, its path names set
  to the line's directory, and lives on main from there. The frozen
  `v2` is the tree of the tag `2026-11-26`.
- `v2.1/` and the date tags `2026-11-26` and `2026-11-30` stay exactly as
  they are, and check.py keeps the freeze over `v2.1/`.
- Later, on 2026-12-05, the owner removed `v2.1/` from main. The tag
  `2026-11-30` keeps it byte for byte, and check.py reads the frozen
  `v2.1` from that tag's tree, as it reads the frozen `v2`.
- The stamp `v2.1` is a new named tag on a later commit, made by
  `scripts/tag.py v2.1`. As in any living line, a clean round adds its
  date tag and moves the head `v2` onto it. Nothing is ever stamped
  onto a history commit; a stamp of v2 below `v2.1` does not exist.
- A pointer at `"v2"` that records no stamp keeps the frozen `v2`, so no
  pointer changes meaning; one that records a stamp follows the line.
- The four tools hold one living set each instead of one threshold:
  `v2` from `v2.1`, and every major from `v3`.

## 10. Stamps are dates, and a line is followed at each run

The owner ruled on 2026-12-05: the stamps are dates, not version names,
and a repository that names the line resolves its latest stamp; an
optional stamp freezes it. This revises §8's tag meaning:

- A stamp is a date tag made whenever a version is named. Its subject
  names the version and its note the round's verdict. The head moves
  onto every stamp. The named tags `v3.0` and `v3.1` were replaced
  the same day by their date tags, `2026-12-05` and `2026-12-05.2`, and
  removed; no named stamp is made.
- `version = "v3"` follows: the architecture test resolves the head at
  each run and reads the latest stamp's check libraries. A follower
  vendors no library. `stamp = "<date tag>"` freezes, as a stamp
  pointer did before.
- A library check may carry a binding day, so a changed pattern warns
  before it fails a follower.

