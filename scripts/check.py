#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Checks for tehas-standard. Python 3.11 or later and git; no network.

1. Every relative link in a Markdown file resolves to a file.
2. A tagged version directory is unchanged: each version tag is a date
   (`YYYY-MM-DD`, or `YYYY-MM-DD.2` for a further version tagged the same
   day) and an annotated tag naming one version (`vN` or `vN.M`).
3. The version a frozen tag names is a directory in its tree, is here, and
   equals its state at the tag. A living line (a major from v3) is exempt
   from the equality: its directory on main is the living text.
4. A living line holds its word: a stamp is a date tag, annotated, naming
   one version of the line ("tehas-standard v3.2"), whose tree holds the
   line's directory `vN/`. It is made whatever the round says; its note
   carries the verdict. The line's head `vN` is an annotated tag on the
   commit of the line's latest stamp ("tehas-standard v3 head at
   2026-12-05"): the stamp of the highest version, the latest date tag
   among its stamps. A line with stamps has a head. No named stamp `vN.M`
   exists: v3.0 and v3.1 were replaced by their date tags on 2026-12-05. Main holds a complete `vN/` directory.
5. `tools/architecture.py.sha256` is the sha256 of `tools/architecture.py`,
   the hash a repository checks its copy against.
6. A line closed to additions (CLOSED) is unchanged since its last stamp.
7. `tools/oracle.sha256` lists exactly the files under `tools/oracle/kit/`,
   each with its sha256, sorted: the list a repository checks its copy of
   the oracle kit against.

Exit 0 when all hold, 1 otherwise, naming each failure.
"""
import datetime
import hashlib
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK = re.compile(r"\]\(([^)\s]+)\)")
TAG = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})(\.([2-9]|[1-9][0-9]+))?")  # a version tag: its tag date
VERSION_DIR = re.compile(r"(?:v|std)[1-9][0-9]*(\.[0-9]+)?")  # vN before std4, stdN from it
LIVING_FROM = 3  # majors from here are born living lines, first stamp vN.0 (proposals/v4-living-line.md §8, revised by the owner 2026-12-04: from v3)
LIVING_SINCE = {"v2": "v2.1"}  # earlier majors ruled living: the line's first living stamp
FROZEN_UNTIL = {"v2": "2026-11-30"}  # and the last date tag of its frozen history, which stays as it is
STAMP_TAG = re.compile(r"((?:v|std)[1-9][0-9]*)\.([0-9][0-9]*)")  # a living line's named stamp, `v3.6` or `std5.8`
HEAD_TAG = re.compile(r"(?:v|std)([1-9][0-9]*)")  # a living line's head: not a version, the moving marker
HEAD_AT = re.compile(r"tehas-standard ((?:v|std)[1-9][0-9]*) head at ([0-9]{4}-[0-9]{2}-[0-9]{2}(?:\.(?:[2-9]|[1-9][0-9]+))?)")
CLOSED = {"v3": "2026-12-06.3"}  # a line closed to additions: its directory stays as at its last stamp (owner 2026-12-06)
LEGACY_STAMPS = set()  # v3.0 and v3.1, once named tags, were replaced by their date tags and removed (owner 2026-12-05)


def living(version) -> bool:
    """Whether the version belongs to a living line: a major from
    LIVING_FROM, or one of LIVING_SINCE (`v2`: its stamps from `v2.1`)."""
    major = version.split(".")[0]
    return rank_of(major)[0] >= LIVING_FROM or major in LIVING_SINCE


def tag_rank(tag):
    """A date tag's place in the order: 2026-11-30 < 2026-11-30.2 < 2026-12-01."""
    m = TAG.fullmatch(tag)
    return (m.group(1), int(m.group(3) or 1))


def history(tag, version) -> bool:
    """Whether a date tag is frozen history of a line that turned living:
    a tag up to FROZEN_UNTIL. It keeps the rule it was made under."""
    last = FROZEN_UNTIL.get(version.split(".")[0])
    return last is not None and tag_rank(tag) <= tag_rank(last)


def first_stamp(line):
    """A living line's first stamp: `vN.0`, or the stamp it turned living at."""
    return LIVING_SINCE.get(line, f"{line}.0")


def subject_of(tag) -> str:
    return subprocess.run(["git", "for-each-ref", "--format=%(contents:subject)", f"refs/tags/{tag}"],
                          cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def contents_of(tag) -> str:
    return subprocess.run(["git", "for-each-ref", "--format=%(contents)", f"refs/tags/{tag}"],
                          cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def commit_of(tag):
    """The commit a tag points at, peeled, or None."""
    r = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{tag}^{{commit}}"],
                       cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def kind_of(tag) -> str:
    return subprocess.run(["git", "cat-file", "-t", tag], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.strip()


def names(subject, version) -> bool:
    """Whether a tag subject names exactly this version (v3 is not v3.1)."""
    return version in [m.group(0) for m in re.finditer(rf"\b{VERSION_DIR.pattern}\b", subject)]


def rank_of(version):
    return tuple(int(n) for n in version.removeprefix("std").removeprefix("v").split("."))


def links() -> list[str]:
    bad = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts or "node_modules" in md.parts:
            continue
        for target in LINK.findall(md.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:", target) or target.startswith("#"):
                continue
            path = (md.parent / target.split("#", 1)[0]).resolve()
            if not path.exists():
                bad.append(f"{md.relative_to(ROOT)}: broken link {target}")
    return bad


def tagged_directories() -> list[str]:
    """The version tags are dates: a tag stamps the day its version was
    tagged. Its annotation names the version it freezes, which is the only
    thing tying a date to a version: the directory it names must be in the
    tag's tree and unchanged since the tag. A version directory that is a
    draft at the tag belongs to no tag yet and says nothing here."""
    out = subprocess.run(["git", "tag", "--list"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    bad = []
    for tag in sorted(t for t in out.split() if TAG.fullmatch(t)):
        try:
            datetime.date.fromisoformat(TAG.fullmatch(tag).group(1))
        except ValueError:
            bad.append(f"{tag}: a version tag names a date, the day it stamps its version")
            continue
        kind = subprocess.run(["git", "cat-file", "-t", tag],
                              cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        subject = subprocess.run(["git", "for-each-ref", f"--format=%(contents:subject)", f"refs/tags/{tag}"],
                                 cwd=ROOT, capture_output=True, text=True, check=True).stdout
        named = [m.group(0) for m in re.finditer(rf"\b{VERSION_DIR.pattern}\b", subject)] if kind == "tag" else []
        if len(named) != 1:
            bad.append(f"{tag}: not an annotated tag naming exactly one version, as \"tehas-standard v3.1\"")
            continue
        version = named[0]
        listing = subprocess.run(["git", "ls-tree", "--name-only", "-d", f"{tag}^{{tree}}"],
                                 cwd=ROOT, capture_output=True, text=True, check=True).stdout
        if living(version) and history(tag, version):
            # frozen history of a line that turned living: the tag froze the
            # version's own directory, and a stamp is never made onto it
            if commit_of(version) is not None and commit_of(version) == commit_of(tag):
                bad.append(f"{tag}: frozen history of {version}, and the named tag {version} sits on its commit; "
                           f"the living stamp lands on a later commit with a date tag of its own")
                continue
            if version not in listing.split():
                bad.append(f"{tag}: names {version}, and its tree has no directory {version}/")
                continue
            # the tag's tree is the frozen statement: the line's own
            # directory lives on main, and a history minor's directory
            # (v2.1/) left main when its line turned living
            continue
        elif living(version):
            # a stamp of a living line: its tree holds the line's own
            # directory; the head rules are living_lines()'s
            if "." not in version:
                bad.append(f"{tag}: names the line {version}; a stamp names a version vN.M of it")
                continue
            line = version.split(".")[0]
            if rank_of(version) < rank_of(first_stamp(line)):
                bad.append(f"{tag}: names {version}, below {line}'s first stamp {first_stamp(line)}; "
                           f"what came before it is frozen history, never restamped")
                continue
            if line not in listing.split() or subprocess.run(
                    ["git", "cat-file", "-e", f"{tag}:{line}/coding.md"], cwd=ROOT,
                    capture_output=True).returncode != 0:
                bad.append(f"{tag}: names {version}, and its tree has no {line}/coding.md "
                           f"(a living line keeps one directory of its own)")
            continue
        if version not in listing.split():
            bad.append(f"{tag}: names {version}, and its tree has no directory {version}/")
            continue
        if not (ROOT / version).is_dir():
            bad.append(f"{tag}: names {version}, and there is no directory {version}/")
            continue
        diff = subprocess.run(["git", "diff", "--quiet", tag, "--", f"{version}/"], cwd=ROOT)
        if diff.returncode != 0:
            bad.append(f"{version}/: changed since the tag {tag}; a correction is a new version")
    return bad


def living_lines() -> list[str]:
    """The living lines (living()): the stamps are the fixed things and
    main is not. A stamp is a date tag naming a version of the line, made
    whatever its round said. The line's head `vN` is an annotated tag, its
    subject reads "tehas-standard v3 head at 2026-12-05", it sits at that
    date tag's commit, and that date tag is the line's latest stamp: the
    one of the highest version, the latest date among that version's
    stamps. A follower reads the head. The legacy named stamps stay as
    they were made; no new named stamp is made. Main holds the line's
    directory, with its coding.md root."""
    tags = subprocess.run(["git", "tag", "--list"], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.split()
    bad = []
    stamps = {}  # line -> {date tag: version}
    for tag in tags:
        if not TAG.fullmatch(tag) or kind_of(tag) != "tag":
            continue  # tagged_directories() names a date tag that is not annotated
        named = [x.group(0) for x in re.finditer(rf"\b{VERSION_DIR.pattern}\b", subject_of(tag))]
        if len(named) != 1 or "." not in named[0] or not living(named[0]) or history(tag, named[0]):
            continue
        stamps.setdefault(named[0].split(".")[0], {})[tag] = named[0]
    majors = set(stamps)
    for tag in tags:
        m = STAMP_TAG.fullmatch(tag)
        if not m or not living(tag):
            continue
        majors.add(m[1])
        if tag not in LEGACY_STAMPS:
            bad.append(f"{tag}: a named stamp; a stamp is a date tag naming its version "
                       f"(scripts/tag.py {tag} makes it), and no named stamp is made")
            continue
        if kind_of(tag) != "tag":
            bad.append(f"{tag}: a legacy stamp is an annotated tag, not a lightweight one")
            continue
        named = [x.group(0) for x in re.finditer(rf"\b{VERSION_DIR.pattern}\b", subject_of(tag))]
        if named != [tag]:
            bad.append(f"{tag}: a legacy stamp's subject names exactly one version, itself: \"tehas-standard {tag}\"")
    majors |= {t for t in tags if HEAD_TAG.fullmatch(t) and living(t)}
    for line in sorted(majors):
        if not (ROOT / line).is_dir():
            bad.append(f"{line}/: the line has tags, and main holds no directory {line}/")
        elif not (ROOT / line / "coding.md").is_file():
            bad.append(f"{line}/coding.md: missing; the line's root names the files valid with it")
    for line in sorted(majors):
        own = stamps.get(line, {})
        head = line if line in tags else None
        if head is None:
            if own:
                bad.append(f"{line}: the line has stamps and no head tag; a follower resolves the line "
                           f"through its head (scripts/tag.py)")
            continue
        if kind_of(head) != "tag":
            bad.append(f"{line}: the line's head is an annotated tag, the one tag that moves")
            continue
        m = HEAD_AT.fullmatch(subject_of(head))
        if not m or m[1] != line:
            bad.append(f"{line}: the head's subject must read \"tehas-standard {line} head at YYYY-MM-DD\", "
                       f"naming its stamp")
            continue
        stamp = m[2]
        if stamp not in own:
            bad.append(f"{line}: the head names {stamp}, and no date tag {stamp} stamps a version of {line}")
            continue
        if commit_of(stamp) != commit_of(head):
            bad.append(f"{line}: the head is not at {stamp}'s commit; it sits at a stamp, never between")
            continue
        latest = max(own, key=lambda t: (rank_of(own[t]), tag_rank(t)))
        if latest != stamp:
            bad.append(f"{line}: the head is at {stamp} ({own[stamp]}), and the line's latest stamp is "
                       f"{latest} ({own[latest]}); the head sits at the latest stamp")
    return bad


def stamp_rows() -> list[str]:
    """VERSIONS.md's table agrees with the stamps of the living lines. For
    each stamp (a date tag naming a version of a living line), the row of
    its version, or else of its line, in the table of "The versions", names the date tag, and the first
    sentence there that names it says "not verified" exactly when the
    tag's note records NOT VERIFIED. The row on main is written by the
    pull request after the stamp (VERSIONS.md "Tags"), so until it lands
    this check names the stamp it misses. And back, for a line born living
    (from v3): each date its row writes as code is a date tag stamping a
    version of that line, so a stamp that was removed is named."""
    text = (ROOT / "VERSIONS.md").read_text(encoding="utf-8")
    if "\n## The versions\n" not in text:
        return ["VERSIONS.md: no section \"The versions\" holding the version table"]
    rows = {}
    for row in text.split("\n## The versions\n", 1)[1].split("\n## ", 1)[0].splitlines():
        m = re.match(r"\| `((?:v|std)[1-9][0-9]*(?:\.[0-9]+)?)`", row)
        if m:
            rows.setdefault(m[1], row)
    bad = []
    tags = subprocess.run(["git", "tag", "--list"], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.split()
    stamped = {}  # date tag -> the version of a living line it stamps
    for tag in tags:
        if not TAG.fullmatch(tag) or kind_of(tag) != "tag":
            continue
        named = [x.group(0) for x in re.finditer(rf"\b{VERSION_DIR.pattern}\b", subject_of(tag))]
        if len(named) != 1 or "." not in named[0] or not living(named[0]) or history(tag, named[0]):
            continue
        version = named[0]
        stamped[tag] = version
        row = rows.get(version) or rows.get(version.split(".")[0])
        if row is None:
            bad.append(f"VERSIONS.md: no row for {version}, stamped {tag}")
            continue
        said = [s for s in re.split(r"(?<=[.;])\s+", row) if f"`{tag}`" in s]
        if not said:
            bad.append(f"VERSIONS.md: the row for {version} does not name its stamp `{tag}`")
            continue
        unverified = "NOT VERIFIED" in contents_of(tag)
        if unverified != ("not verified" in said[0].lower()):
            bad.append(f"VERSIONS.md: the row says {tag} is {'not verified' if 'not verified' in said[0].lower() else 'verified'}, "
                       f"and its note says {'NOT VERIFIED' if unverified else 'conformant'}")
    # And back: a date a born-living line's row writes as code is one of
    # the line's stamps. A stamp never moves and is never removed, so a row
    # that names a date with no tag names a stamp that is gone.
    for line, row in rows.items():
        if "." in line or rank_of(line)[0] < LIVING_FROM:
            continue  # a row of frozen history also names its rounds' dates
        for date in dict.fromkeys(m[1] for m in re.finditer(rf"`({TAG.pattern})`", row)):
            if date not in stamped:
                bad.append(f"VERSIONS.md: the row for {line} names `{date}`, and there is no such tag "
                           f"stamping a version of {line}; a stamp is never removed")
            elif stamped[date].split(".")[0] != line:
                bad.append(f"VERSIONS.md: the row for {line} names `{date}`, and that tag stamps {stamped[date]}")
    return bad


def architecture_hash() -> list[str]:
    script = ROOT / "tools" / "architecture.py"
    published = ROOT / "tools" / "architecture.py.sha256"
    if not published.is_file():
        return ["tools/architecture.py.sha256: missing"]
    want = f"{hashlib.sha256(script.read_bytes()).hexdigest()}  architecture.py\n"
    if published.read_text(encoding="utf-8") != want:
        return [f"tools/architecture.py.sha256: not the hash of tools/architecture.py; write: {want.strip()}"]
    return []


def oracle_hashes() -> list[str]:
    kit = ROOT / "tools" / "oracle" / "kit"
    published = ROOT / "tools" / "oracle.sha256"
    if not published.is_file():
        return ["tools/oracle.sha256: missing"]
    files = sorted(p for p in kit.rglob("*") if p.is_file())
    want = "".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(kit.parent).as_posix()}\n" for p in files
    )
    if published.read_text(encoding="utf-8") != want:
        return [f"tools/oracle.sha256: not the hashes of tools/oracle/kit/; write:\n{want.rstrip()}"]
    return []


def closed_lines() -> list[str]:
    """A line closed to additions (CLOSED) keeps its directory on main as
    it was at its last stamp: a rule or a fix goes to the line after it."""
    bad = []
    for line, tag in CLOSED.items():
        if subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}"], cwd=ROOT,
                          capture_output=True).returncode != 0:
            bad.append(f"{line}: closed at the stamp {tag}, and there is no such tag")
            continue
        if subprocess.run(["git", "diff", "--quiet", tag, "--", f"{line}/"], cwd=ROOT).returncode != 0:
            bad.append(f"{line}/: changed since {tag}; the line {line} is closed, and an addition goes to the next line")
    return bad


def main() -> int:
    bad = links() + tagged_directories() + living_lines() + stamp_rows() + closed_lines() + architecture_hash() + oracle_hashes()
    for line in bad:
        print(line)
    print("ok" if not bad else f"{len(bad)} failure(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
