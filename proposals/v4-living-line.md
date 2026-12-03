# Proposal: the living line

Status: draft proposal of 2026-12-03. It is not standard text and
changes nothing. It describes the scheme proposed for tehas-standard
from v4, from the owner's direction of 2026-12-03. While it is open,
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
  `v3.1`, `v3.2` and up. The directory on main is live: it always holds
  the text of the line's latest stamp.
- **A minor is a change plus a stamp.** The change edits the line's
  directory on main. The stamp is an annotated tag named for the
  version, `v3.2`, whose subject names the version and whose body
  carries the version's changelog entry and the round's verdict, as any
  stamp does today.
- **Versions are explicit.** A pointer names one stamp: `version =
  "v3.2"`. The complete statement of `v3.2` is the `v3/` directory of
  the tree at tag `v3.2`. There is no latest-of-the-line pointer and no
  moving target: a part reads what it named, from the stamp it named.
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

## 4. The tools resolve a version through its stamp

- **The architecture script** (`tools/architecture.py`). A version
  string is `vN` or `vN.M`. Today the script keys a version by a
  directory of that name under the checkout it is given. Proposed: the
  script reads the version from the line's directory in the tree of the
  named stamp, and refuses a version whose stamp does not exist or
  whose stamp's subject names another version. *Checked:* the script's
  own errors, and its test file.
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
  same day), and the named tag. *Checked:* tag.py refuses to make a
  named tag that exists; a stamp never moves, a correction is the next
  minor.

## 5. The freeze check moves from directories to stamps

Today `scripts/check.py` reads each date tag, finds the version
directories in its tree, and refuses any change to them since. For a
living line the same guarantee comes from the stamps:

- Every named stamp exists, is annotated, and its subject names exactly
  one version. *Checked:* check.py, the subject read it already has.
- The named tag and the date tag of one stamp point at the same commit.
  *Checked:* check.py.
- The line directory on main equals the line directory at the line's
  latest stamp: main is never ahead of its last stamp. *Checked:*
  check.py, a diff of the two trees over the line's directory.
- The date tag's message keeps naming the version it freezes. *Checked:*
  check.py, unchanged.

## 6. Tag names, and the links that need them

- **Names.** `vN` for a line's first stamp, `vN.M` for each minor,
  `M` from 1. A name is unique and never moved. The date tag tells the
  when; the name gives the where.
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
- The machinery named in §4 and §5: `scripts/check.py`
  (`tagged_directories`), `scripts/tag.py` (`new_tag`),
  `tools/architecture.py` (the version key), `tools/dot_tehas.py` (the
  copy paths).

## 8. The open call

v3 has no stamp yet. Either the tooling lands first and the living rule
binds v3 before its first stamp (no part pins v3, so nothing breaks),
or v3 is stamped under today's scheme and the living line begins with
v4. Both paths close cleanly; the round decides which.
