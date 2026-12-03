#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Checks for tehas-standard. Python 3.11 or later and git; no network.

1. Every relative link in a Markdown file resolves to a file.
2. A tagged version directory is unchanged: each version tag is a date
   (`YYYY-MM-DD`, or `YYYY-MM-DD.2` for a further version tagged the same
   day) and an annotated tag naming one version (`vN` or `vN.M`).
3. The version a tag names is a directory in its tree, is here, and
   equals its state at the tag.
4. `tools/architecture.py.sha256` is the sha256 of `tools/architecture.py`,
   the hash a repository checks its copy against.
5. `tools/oracle.sha256` lists exactly the files under `tools/oracle/kit/`,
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
    bad = links() + tagged_directories() + architecture_hash() + oracle_hashes()
    for line in bad:
        print(line)
    print("ok" if not bad else f"{len(bad)} failure(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
