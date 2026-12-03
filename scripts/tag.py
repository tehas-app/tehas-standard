#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Verifies the reference implementations, and tags tehas-standard.

    scripts/tag.py verify  --repo DIR [--repo DIR ...]
    scripts/tag.py <version> --repo DIR [--repo DIR ...] [--ref REF] [--dry-run]

The standard is universal; the implementations that stand as its evidence
are each owner's own, given as `--repo` (for tehas: the factory, the
industry and the obeya). A reference is always a specific version of an implementation: its
latest stable release (a `vN.M.P` tag, prereleases aside) whose pointer
declares a given tehas-standard version. The scan of an implementation's
releases runs newest first and stops at the latest that declares each
standard version it meets: older releases are never re-verified. The
numbers are the app's own and say nothing about the standard: if
`v13.3.6` declares `v2`, it is the reference for `v2`; if `v13.3.7`
declares `v3`, it is the one for `v3`, not `v13.3.0`.

Each reference is verified against its declared version at that version's
tag (at HEAD while the version is a draft): the release's tree is taken
into a temporary worktree and the version's canonical architecture
script runs on it. A reference that does not hold is not conformant and
can never be labelled conformant; the implementation takes a minor or
patch release of its own up to the version.

`verify` prints the reference line of every implementation and its
verdict, and exits 1 when any reference is not conformant.

`<version>` is the tagging round, the whole workflow:

1. the working tree of this repository is clean, and HEAD's tree holds
   the complete version directory (`<version>/coding.md`);
2. VERSIONS.md holds the version's row and CHANGELOG.md its entry, and no
   tag names the version yet;
3. this repository passes its own check (`scripts/check.py`) and the
   tools' tests;
4. each `--repo` has a reference for the version: its latest stable
   release declaring it, conformant at it;
5. the annotated tag is made on HEAD: today's UTC date, `.2` and up for a
   further version tagged the same day, its subject naming the version
   and its body carrying that version's CHANGELOG.md notes: the changes
   between the stamped standards, which may cover several standards in
   one release.

`--dry-run` reads and reports without tagging. Exit 0 when the tag
stands (or would), 1 otherwise, naming each failure.
"""
import argparse
import datetime
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
STANDARD_URL = "https://github.com/tehas-app/tehas-standard"
VERSION = re.compile(r"v[1-9][0-9]*(\.[0-9]+)?")
DATE_TAG = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})(?:\.([2-9]|[1-9][0-9]+))?")
APP_TAG = re.compile(r"v([0-9]+)\.([0-9]+)\.([0-9]+)$")  # stable releases: prereleases aside
POINTERS = (".tehas/tehas.toml", "tehas.toml")


def git(*args, cwd=ROOT, capture=True):
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=capture, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout or ""


def git_ok(*args, cwd=ROOT):
    """The stdout of a git command, or None when it fails."""
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


def app_tags(repo: pathlib.Path) -> list[str]:
    """The repository's stable release tags, newest first."""
    tags = [t for t in git("tag", "--list", cwd=repo).split() if APP_TAG.fullmatch(t)]
    return sorted(tags, key=lambda t: tuple(int(x) for x in APP_TAG.fullmatch(t).groups()), reverse=True)


def declared(repo: pathlib.Path, tag: str):
    """The tehas-standard version the release declares, or None."""
    found = [(p, out) for p in POINTERS if (out := git_ok("show", f"{tag}:{p}", cwd=repo)) is not None]
    if len(found) != 1:
        return None
    doc = tomllib.loads(found[0][1])
    standard = doc.get("standard") or {}
    version = standard.get("version", "")
    return version if standard.get("url") == STANDARD_URL and VERSION.fullmatch(version) else None


def references(repo: pathlib.Path) -> dict:
    """Each standard version to the latest stable release declaring it."""
    refs = {}
    for tag in app_tags(repo):
        version = declared(repo, tag)
        if version and version not in refs:
            refs[version] = tag
    return refs


def standard_tag(version) -> str:
    """The tag that names the version, or None while it is a draft."""
    for tag in sorted(git("tag", "--list").split()):
        if DATE_TAG.fullmatch(tag) and re.search(rf"\b{re.escape(version)}\b",
                                                 git("for-each-ref", f"--format=%(contents)",
                                                     f"refs/tags/{tag}", cwd=ROOT)):
            return tag
    return None


def conformant(repo: pathlib.Path, app_tag: str, version):
    """(ok, note): the release's tree, run by the version's canonical script."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="tehas-reference-"))
    work = tmp / "tree"
    try:
        git("worktree", "add", "--detach", str(work), app_tag, cwd=repo)
        script = tmp / "architecture.py"
        source = standard_tag(version) or "HEAD"
        script.write_text(git("show", f"{source}:tools/architecture.py", cwd=ROOT), encoding="utf-8")
        out = subprocess.run([sys.executable, "-I", str(script), "--root", str(work)],
                             cwd=ROOT, capture_output=True, text=True)
        tail = (out.stdout + out.stderr).strip().splitlines()
        return out.returncode == 0, (tail[-1] if tail else "no output")
    finally:
        git_ok("worktree", "remove", "--force", str(work), cwd=repo)
        shutil.rmtree(tmp, ignore_errors=True)


def review(repo: pathlib.Path, only=None) -> list[str]:
    """The reference lines of one implementation; errors as verdicts."""
    if git_ok("rev-parse", "--git-dir", cwd=repo) is None:
        return [f"{repo}: not a git repository"]
    refs = references(repo)
    if not refs:
        return [f"{repo}: no stable release declares a tehas-standard version; "
                "nothing there can be labelled conformant"]
    bad = []
    for version, tag in sorted(refs.items(), key=lambda kv: [-int(x) for x in kv[0][1:].split(".")]):
        if only and version != only:
            continue
        ok, note = conformant(repo, tag, version)
        if ok:
            print(f"{repo}: {tag} is the reference for {version}: conformant")
        else:
            print(f"{repo}: {tag} is the reference for {version}: not conformant ({note})")
            bad.append(f"{repo}: {tag} is not conformant at {version}; it can never be labelled conformant")
    if only and only not in refs:
        bad.append(f"{repo}: no stable release declares {only}; the reference for it is the "
                   "latest release that declares it")
    return bad


def changelog_notes(version):
    """The version's CHANGELOG.md section: the notes between the stamped
    standards, or None when it has none."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    section = re.search(rf"^## {re.escape(version)}(?: \(draft\))?\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return section.group(1).strip() if section else None


def preflight(version) -> list[str]:
    bad = []
    if git("status", "--porcelain").strip():
        bad.append("the working tree is not clean; commit the version first")
    if not VERSION.fullmatch(version):
        return [f"{version}: not a version such as v3.1"]
    if not git("ls-tree", "HEAD", "--name-only", f"{version}/coding.md").strip():
        bad.append(f"HEAD holds no {version}/coding.md; commit the complete version directory first")
    if not (ROOT / version / "coding.md").is_file():
        bad.append(f"{version}/coding.md: not on disk; the tag freezes a complete directory")
    if not re.search(rf"\b{re.escape(version)}\b", (ROOT / "VERSIONS.md").read_text(encoding="utf-8")):
        bad.append(f"VERSIONS.md: no row for {version}")
    if changelog_notes(version) is None:
        bad.append(f"CHANGELOG.md: no section for {version}; the tag note carries it")
    for tag in git("tag", "--list").split():
        subject = (git("for-each-ref", f"--format=%(contents:subject)", f"refs/tags/{tag}") or "").splitlines()
        if DATE_TAG.fullmatch(tag) and subject and re.search(rf"\b{re.escape(version)}\b", subject[0]):
            bad.append(f"the tag {tag} already names {version}")
    return bad


def self_check() -> list[str]:
    bad = []
    for cmd in ([sys.executable, "-I", "scripts/check.py"],
                [sys.executable, "-I", "-m", "unittest", "discover", "-s", "tools", "-p", "*_test.py"]):
        out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if out.returncode != 0:
            tail = (out.stdout + out.stderr).strip().splitlines()
            bad.append(f"{' '.join(cmd[2:])}: not clean; " + (tail[-1] if tail else "no output"))
    return bad


def new_tag() -> str:
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    taken = set()
    for tag in git("tag", "--list").split():
        m = DATE_TAG.fullmatch(tag)
        if m and m.group(1) == today:
            taken.add(int(m.group(2) or 1))
    return today if 1 not in taken else f"{today}.{max(taken) + 1}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[1])
    ap.add_argument("command", help="the version to tag, or verify")
    ap.add_argument("--repo", action="append", required=True, type=pathlib.Path,
                    help="a verified implementation, one flag each (the factory, the industry, the obeya)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if a.command == "verify":
        bad = [e for repo in a.repo for e in review(repo.resolve())]
        for line in bad:
            print(line, file=sys.stderr)
        print("all references conformant" if not bad else f"{len(bad)} failure(s)")
        return 1 if bad else 0

    bad = preflight(a.command) + self_check() + [e for repo in a.repo for e in review(repo.resolve(), only=a.command)]
    for line in bad:
        print(line, file=sys.stderr)
    if bad:
        print(f"{len(bad)} failure(s); the version is not tagged")
        print("an implementation that fails a round takes a minor or patch release of "
              "its own up to the version; the tag follows the clean round")
        return 1
    tag = new_tag()
    notes = changelog_notes(a.command)
    if a.dry_run:
        print(f"dry run: would tag {tag} for {a.command}, its note the changelog entry of {a.command}")
        return 0
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="tehas-tag-"))
    try:
        message = tmp / "tag-message"
        message.write_text(f"tehas-standard {a.command}\n\n{notes}\n", encoding="utf-8")
        git("tag", "-a", "-F", str(message), tag, "HEAD")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"tagged {tag}: tehas-standard {a.command}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
