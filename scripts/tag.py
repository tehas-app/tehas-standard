#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Stamps tehas-standard versions, and rounds the references.

    scripts/tag.py verify  --repo DIR [--repo DIR ...]
    scripts/tag.py <version> --repo DIR [--repo DIR ...] [--dry-run]

The stamp and the label are separate facts.

A date tag is a hard timestamped snapshot: the annotated tag on the
commit whose tree holds the version, frozen whatever the references say.
Anyone may follow a stamped version at their own risk, and know they
have no reference to rely on until a round says otherwise.

A reference is always a specific version of an implementation: its
latest stable release (a `vN.M.P` tag, prereleases aside) whose pointer
declares a given tehas-standard version. The scan of an implementation's
releases runs newest first and stops at the latest that declares each
standard version it meets: older releases are never re-verified. The
numbers are the app's own and say nothing about the standard: if
`v13.3.7` declares `v2`, it is the reference for `v2`; if `v13.3.8`
declares `v3`, it is the one for `v3`, not `v13.3.7`. Each implementation
is given as `--repo` (for tehas: the factory, the industry and the
obeya; the standard itself is universal, and each owner names its own
evidence).

`verify` runs the round without stamping: each reference's tree, taken
into a temporary worktree, runs by its declared version's canonical
architecture script (at HEAD while that version is a draft). A reference
that does not hold is not conformant and can never be labelled
conformant; the implementation takes a minor or patch release of its own
up to the version. The standard is never loosened for a failing round.

`<version>` is the stamping round: this repository must be clean (a
clean tree, the version's row in VERSIONS.md and its entry in
CHANGELOG.md, `scripts/check.py` and the tools' tests passing), then the
round runs and its verdict joins the tag's note after the changelog
entry. The tag: today's UTC date, `.2` and up for a further version the
same day, its subject naming the version. A failing round stamps all the
same, and the stamp then carries the words that say so. `--dry-run`
reads and reports without stamping.

A living line (a major from v3) stamps a pair: the same message on the
named tag, `v4.1`, on the same commit as the date tag. Its directory is
the line's, `v4/`, which lives on main and is never copied per minor.
When the round was clean the same run fast-forwards the line's head onto
the stamp: the annotated tag `v4`, subject "tehas-standard v4 head at
v4.1". Only a clean round moves the head, and the head only ever moves
forward, onto a stamp. Followers resolve a line pointer through the head.

An x-line (v3, v3.1, ...) carries additions and small refinements only;
a removal or a large change opens a new major. Exit 0 when the stamp
stands (or would), 1 when the round cannot run or verify found a
reference that does not hold.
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
LIVING_MAJOR = 3  # from here a major is a living line (proposals/v4-living-line.md §8, revised by the owner 2026-12-04: from v3)
HEAD_AT = re.compile(r"tehas-standard (v[1-9][0-9]*) head at (v[1-9][0-9]*\.[0-9][0-9]*)")


def living(version) -> bool:
    """Whether the version belongs to a living line: a major from LIVING_MAJOR."""
    return int(version[1:].split(".")[0]) >= LIVING_MAJOR


def line_of(version) -> str:
    """The line's directory and head tag: `v4` for `v4` and `v4.2`."""
    return version.split(".")[0]


def rank_of(version):
    """A version's place in the order: v4 < v4.2 < v4.10."""
    return tuple(int(n) for n in version[1:].split("."))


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


def reference_key(version) -> str:
    """What a declared version is a reference for: a frozen version itself,
    a living line's stamp or line pointer (`v3.1`, `v3`) its line, `v3`."""
    return line_of(version) if living(version) else version


def references(repo: pathlib.Path) -> dict:
    """Each frozen version, and each living line, to the latest stable
    release declaring it."""
    refs = {}
    for tag in app_tags(repo):
        version = declared(repo, tag)
        if version and reference_key(version) not in refs:
            refs[reference_key(version)] = tag
    return refs


def names(subject, version) -> bool:
    """Whether a tag subject names exactly this version: `v3` is not named
    by "tehas-standard v3.1"."""
    return version in [m.group(0) for m in re.finditer(rf"\b{VERSION.pattern}\b", subject)]


def standard_tag(version) -> str:
    """The tag that names the version, or None while it is a draft."""
    for tag in sorted(git("tag", "--list").split()):
        if DATE_TAG.fullmatch(tag) and names(git("for-each-ref", f"--format=%(contents:subject)",
                                                  f"refs/tags/{tag}", cwd=ROOT), version):
            return tag
    return None


def script_source(key, stamping) -> str:
    """The commit whose script runs a round for `key`. A frozen version's
    is its tag (HEAD while a draft). A living line's is HEAD when stamping,
    the commit about to be stamped, else its head tag (HEAD until a
    clean round makes one)."""
    if not living(key):
        return standard_tag(key) or "HEAD"
    if stamping:
        return "HEAD"
    return key if git_ok("rev-parse", "--verify", "--quiet", f"refs/tags/{key}^{{commit}}") else "HEAD"


def conformant(repo: pathlib.Path, app_tag: str, version, stamping=False):
    """(ok, note): the release's tree, run by the version's canonical script."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="tehas-reference-"))
    work = tmp / "tree"
    try:
        git("worktree", "add", "--detach", str(work), app_tag, cwd=repo)
        script = tmp / "architecture.py"
        source = script_source(version, stamping)
        script.write_text(git("show", f"{source}:tools/architecture.py", cwd=ROOT), encoding="utf-8")
        out = subprocess.run([sys.executable, "-I", str(script), "--root", str(work)],
                             cwd=ROOT, capture_output=True, text=True)
        tail = (out.stdout + out.stderr).strip().splitlines()
        return out.returncode == 0, (tail[-1] if tail else "no output")
    finally:
        git_ok("worktree", "remove", "--force", str(work), cwd=repo)
        shutil.rmtree(tmp, ignore_errors=True)


def round_lines(repos, only=None):
    """The round's verdict lines, the failing ones among them, and the
    lines about the version the stamp would name (when `only` is set)."""
    lines, bad, for_version = [], [], []
    want = reference_key(only) if only else None  # a living stamp's references declare its line
    for repo in repos:
        if git_ok("rev-parse", "--git-dir", cwd=repo) is None:
            bad.append(f"{repo}: not a git repository")
            continue
        refs = references(repo)
        if not refs:
            bad.append(f"{repo}: no stable release declares a tehas-standard version; "
                       "nothing there can be labelled conformant")
            continue
        for version, tag in sorted(refs.items(), key=lambda kv: [-int(x) for x in kv[0][1:].split(".")]):
            if want and version != want:
                continue
            ok, note = conformant(repo, tag, version, stamping=bool(only))
            line = f"{repo}: {tag} is the reference for {version}: {'conformant' if ok else f'not conformant ({note})'}"
            lines.append(line)
            if version == want:
                for_version.append(f"{repo.name}: {tag} at {version} {'conformant' if ok else 'not conformant'}")
            if not ok:
                bad.append(f"{repo}: {tag} is not conformant at {version}; it can never be labelled conformant")
        if want and want not in refs:
            line = f"{repo}: no stable release declares {want}; it cannot be conformant"
            lines.append(line)
            bad.append(line)
            for_version.append(f"{repo.name}: no release declares {want}")
    return lines, bad, for_version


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
    directory = line_of(version) if living(version) else version
    if living(version) and "." not in version:
        bad.append(f"{version}: a living line is stamped as vN.M, its first stamp is {version}.0")
    if not git("ls-tree", "HEAD", "--name-only", f"{directory}/coding.md").strip():
        what = "line" if living(version) else "version"
        bad.append(f"HEAD holds no {directory}/coding.md; commit the complete {what} directory first")
    if not (ROOT / directory / "coding.md").is_file():
        bad.append(f"{directory}/coding.md: not on disk; the tag freezes a complete directory")
    if living(version):
        if git_ok("cat-file", "-t", f"refs/tags/{version}") is not None:
            bad.append(f"the tag {version} exists already; a stamp never moves, a correction is the next minor")
        head = line_of(version)
        subject = (git_ok("for-each-ref", "--format=%(contents:subject)", f"refs/tags/{head}") or "").splitlines()
        if subject:
            m = HEAD_AT.fullmatch(subject[0])
            if not m or m[1] != head:
                bad.append(f"the head {head} subject must be \"tehas-standard {head} head at {head}.M\"")
            elif rank_of(m[2]) >= rank_of(version):
                bad.append(f"the head {head} is already at {m[2]}; stamps and the head only move forward")
    if not re.search(rf"\b{re.escape(version)}\b", (ROOT / "VERSIONS.md").read_text(encoding="utf-8")):
        bad.append(f"VERSIONS.md: no row for {version}")
    if changelog_notes(version) is None:
        bad.append(f"CHANGELOG.md: no section for {version}; the tag note carries it")
    for tag in git("tag", "--list").split():
        subject = (git("for-each-ref", f"--format=%(contents:subject)", f"refs/tags/{tag}") or "").splitlines()
        if DATE_TAG.fullmatch(tag) and subject and names(subject[0], version):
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
    ap.add_argument("command", help="the version to stamp, or verify")
    ap.add_argument("--repo", action="append", required=True, type=pathlib.Path,
                    help="a verified implementation, one flag each (the factory, the industry, the obeya)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    repos = [r.resolve() for r in a.repo]

    if a.command == "verify":
        lines, bad, _ = round_lines(repos)
        for line in lines:
            print(line)
        for line in bad:
            print(line, file=sys.stderr)
        print("all references conformant" if not bad else f"{len(bad)} failure(s)")
        return 1 if bad else 0

    bad = preflight(a.command) + self_check()
    for line in bad:
        print(line, file=sys.stderr)
    if bad:
        print(f"{len(bad)} failure(s); the version is not stamped")
        return 1
    lines, bad, for_version = round_lines(repos, only=a.command)
    for line in lines:
        print(line)
    stamp = "verified" if not bad else "unverified"
    if bad:
        print("the stamp stands all the same: this version is stamped, not verified; "
              "a failing reference takes a minor or patch of its own up to the version, "
              "and the conformant label follows the clean round", file=sys.stderr)
    tag = new_tag()
    note = f"{changelog_notes(a.command)}\n\nReferences at stamp time " \
           f"({datetime.datetime.now(datetime.timezone.utc).date().isoformat()} UTC): " \
           f"{'conformant' if not bad else 'NOT VERIFIED'}\n" + "\n".join(for_version) + "\n"
    pair = living(a.command)
    head = line_of(a.command) if pair else None
    if pair and not bad:
        old = (git_ok("rev-parse", "--verify", "--quiet", f"refs/tags/{head}^{{commit}}") or "").strip()
        if old and git_ok("merge-base", "--is-ancestor", old, "HEAD") is None:
            print(f"the head {head} does not reach HEAD; the head only moves forward onto a clean stamp",
                  file=sys.stderr)
            return 1
    extra = ""
    if pair:
        extra = f", with the named tag {a.command}" + \
                (f" and the head {head} onto it" if not bad else f" (the head {head} stays: the round was not clean)")
    if a.dry_run:
        print(f"dry run: would stamp {tag} for {a.command}, {stamp}{extra}")
        return 0
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="tehas-stamp-"))
    try:
        message = tmp / "tag-message"
        message.write_text(f"tehas-standard {a.command}\n\n{note}", encoding="utf-8")
        git("tag", "-a", "-F", str(message), tag, "HEAD")
        if pair:
            git("tag", "-a", "-F", str(message), a.command, "HEAD")
        if pair and not bad:
            head_message = tmp / "head-message"
            head_message.write_text(f"tehas-standard {head} head at {a.command}\n\n{note}", encoding="utf-8")
            git("tag", "-f", "-a", "-F", str(head_message), head, "HEAD")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"stamped {tag}: tehas-standard {a.command}, {stamp}")
    if pair:
        print(f"stamped {a.command} on the same commit"
              + (f"; the head {head} now sits at it" if not bad else f"; the head {head} stays: the round was not clean"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
