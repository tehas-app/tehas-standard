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
4. A living line holds its word: each named stamp `vN.M` is an annotated
   tag naming exactly itself. A date tag on a living line is made only by
   a clean round: it sits on its named stamp's commit, names it, and
   carries the verdict "conformant". A named stamp with no date tag is not
   verified. The line's head `vN` is an annotated tag at the line's latest
   verified stamp ("tehas-standard v3 head at v3.2"); and main holds a
   complete `vN/` directory.
5. `tools/architecture.py.sha256` is the sha256 of `tools/architecture.py`,
   the hash a repository checks its copy against.
6. `tools/oracle.sha256` lists exactly the files under `tools/oracle/kit/`,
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
VERSION_DIR = re.compile(r"v[1-9][0-9]*(\.[0-9]+)?")
LIVING_FROM = 3  # majors from here are born living lines, first stamp vN.0 (proposals/v4-living-line.md §8, revised by the owner 2026-12-04: from v3)
LIVING_SINCE = {"v2": "v2.1"}  # earlier majors ruled living: the line's first living stamp
FROZEN_UNTIL = {"v2": "2026-11-30"}  # and the last date tag of its frozen history, which stays as it is
STAMP_TAG = re.compile(r"v([1-9][0-9]*)\.([0-9][0-9]*)")  # a living line's named stamp
HEAD_TAG = re.compile(r"v([1-9][0-9]*)")  # a living line's head: not a version, the moving marker
HEAD_AT = re.compile(r"tehas-standard (v[1-9][0-9]*) head at (v[1-9][0-9]*\.[0-9][0-9]*)")


def living(version) -> bool:
    """Whether the version belongs to a living line: a major from
    LIVING_FROM, or one of LIVING_SINCE (`v2`: its stamps from `v2.1`)."""
    major = version.split(".")[0]
    return int(major[1:]) >= LIVING_FROM or major in LIVING_SINCE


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
    return tuple(int(n) for n in version[1:].split("."))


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
            # a living line keeps one directory that lives: the stamp's tree
            # holds `vN/`, and the pair and head rules are living_lines()'s
            if "." not in version:
                bad.append(f"{tag}: names the line {version}; a living line is stamped as vN.M")
                continue
            directory = version.split(".")[0]
            if directory not in listing.split():
                bad.append(f"{tag}: names {version}, and its tree has no directory {directory}/ "
                           f"(a living line keeps one directory of its own)")
                continue
            if commit_of(version) is None:
                bad.append(f"{tag}: names {version}, and there is no named tag {version}; "
                           f"a date tag verifies a named stamp (scripts/tag.py)")
            elif commit_of(version) != commit_of(tag):
                bad.append(f"{tag}: names {version}, and is not on its commit; "
                           f"a date tag verifies a named stamp where it stands")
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
    """The living lines (living()): the stamps are the fixed
    things and main is not. A named stamp `vN.M` is an annotated tag whose
    subject names exactly itself. A date tag on its commit says a clean
    round verified it; no other date tag is made on a living line. The
    line's head `vN` is an annotated tag, its subject reads "tehas-standard
    v3 head at v3.2", it sits at that stamp's commit, and that stamp is the
    line's latest verified one: a follower reads the head. Main holds the
    line's directory, with its coding.md root."""
    tags = subprocess.run(["git", "tag", "--list"], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.split()
    dates = [t for t in tags if TAG.fullmatch(t)]
    majors = sorted({f"v{m[1]}" for t in tags for m in [STAMP_TAG.fullmatch(t), HEAD_TAG.fullmatch(t)]
                     if m and living(f"v{m[1]}")})
    bad = []
    for line in majors:
        if not (ROOT / line).is_dir():
            bad.append(f"{line}/: the line has tags, and main holds no directory {line}/")
        elif not (ROOT / line / "coding.md").is_file():
            bad.append(f"{line}/coding.md: missing; the line's root names the files valid with it")
    stamps = {}  # stamp name -> (rank, clean)
    for tag in tags:
        m = STAMP_TAG.fullmatch(tag)
        if not m or not living(tag):
            continue
        if rank_of(tag) < rank_of(first_stamp(f"v{m[1]}")):
            bad.append(f"{tag}: below v{m[1]}'s first stamp {first_stamp(f'v{m[1]}')}; "
                       f"what came before it is frozen history, never restamped")
            continue
        if kind_of(tag) != "tag":
            bad.append(f"{tag}: a living stamp is an annotated tag, not a lightweight one")
            continue
        named = [x.group(0) for x in re.finditer(rf"\b{VERSION_DIR.pattern}\b", subject_of(tag))]
        if named != [tag]:
            bad.append(f"{tag}: a stamp's subject names exactly one version, itself: \"tehas-standard {tag}\"")
            continue
        # verified: a date tag on its commit, made by a clean round only
        partners = [d for d in dates if commit_of(d) == commit_of(tag)]
        clean = False
        for d in partners:
            body = contents_of(d)
            if names(subject_of(d), tag) and "conformant" in body and "NOT VERIFIED" not in body:
                clean = True
            else:
                bad.append(f"{d}: a date tag on {tag}'s commit says its references held; "
                           f"it names {tag} and carries the clean round (scripts/tag.py)")
        stamps[tag] = (rank_of(tag), clean)
    for line in majors:
        head = line if line in tags else None
        clean = [t for t, (r, ok) in stamps.items() if ok and t.startswith(f"{line}.")]
        if head is None:
            if clean:
                bad.append(f"{line}: {max(clean, key=lambda t: stamps[t][0])} passed its round, and the line has "
                           f"no head tag; a follower resolves the line through its head (scripts/tag.py)")
            continue
        if kind_of(head) != "tag":
            bad.append(f"{line}: the line's head is an annotated tag, the one tag that moves")
            continue
        m = HEAD_AT.fullmatch(subject_of(head))
        if not m or m[1] != line:
            bad.append(f"{line}: the head's subject must read \"tehas-standard {line} head at {line}.M\"")
            continue
        stamp = m[2]
        if stamp not in stamps:
            bad.append(f"{line}: the head names {stamp}, and no annotated named tag {stamp} is here")
            continue
        if commit_of(stamp) != commit_of(head):
            bad.append(f"{line}: the head is not at {stamp}'s commit; it sits at a stamp, never between")
            continue
        if not stamps[stamp][1]:
            bad.append(f"{line}: the head sits at {stamp}, whose round was not clean; "
                       f"only a clean round moves the head")
            continue
        if clean and stamps[stamp][0] < max(stamps[t][0] for t in clean):
            latest = max(clean, key=lambda t: stamps[t][0])
            bad.append(f"{line}: the head is at {stamp}, and {latest} passed its round; "
                       f"the head sits at the line's latest verified stamp")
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


def main() -> int:
    bad = links() + tagged_directories() + living_lines() + architecture_hash() + oracle_hashes()
    for line in bad:
        print(line)
    print("ok" if not bad else f"{len(bad)} failure(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
