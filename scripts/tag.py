#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Stamps tehas-standard versions, and rounds the references.

    scripts/tag.py verify  --repo DIR [--repo DIR ...]
    scripts/tag.py <version> --repo DIR [--repo DIR ...] [--dry-run]

A date tag says the references held. It is made only by a clean round:
every reference given holds at its latest stable release declaring the
version. A round that is not clean makes no date tag.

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
entry. `--dry-run` reads and reports without tagging.

A living line (a major from v3, and v2 from its stamp v2.1) names its
versions: the annotated tag `v3.1` on the commit being stamped, made
whatever the round says, so implementations can release at it; its directory is the line's, `v3/`,
which lives on main and is never copied per minor. A clean round adds
the date tag (today's UTC date, `.2` and up for a further one the same
day) on the same commit and fast-forwards the line's head onto it: the
annotated tag `v3`, subject "tehas-standard v3 head at v3.1". A round
that is not clean leaves the named tag not verified, with no date tag,
and the head stays. Run `<version>` again once the references release at
it: on a named tag that exists, the round runs by that tag's script, and
a clean one adds the date tag and moves the head; one that is not clean
changes nothing. Followers resolve a line pointer through the head.

A frozen version (v1) is tagged by its date tag alone, and only on a
clean round. The date tags 2026-11-26 (v2) and 2026-11-30 (v2.1) are
frozen history and stay as they are; the v2 line lives from a new
named stamp v2.1 beside them.

A line (v3, v3.1, ...) carries additions and small refinements only;
a removal or a large change opens a new major. Exit 0 when the tags are
made (or would be), and when a new named tag stands unverified; 1 when
the round cannot run, verify found a reference that does not hold, or a
frozen version or an existing named tag was not verified.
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
LIVING_FROM = 3  # majors from here are born living lines, first stamp vN.0 (proposals/v4-living-line.md §8, revised by the owner 2026-12-04: from v3)
LIVING_SINCE = {"v2": "v2.1"}  # earlier majors ruled living: the line's first living stamp
FROZEN_UNTIL = {"v2": "2026-11-30"}  # and the last date tag of its frozen history, which stays as it is
HEAD_AT = re.compile(r"tehas-standard (v[1-9][0-9]*) head at (v[1-9][0-9]*\.[0-9][0-9]*)")


def living(version) -> bool:
    """Whether the version belongs to a living line: a major from
    LIVING_FROM, or one of LIVING_SINCE (`v2`: its stamps from `v2.1`)."""
    return int(version[1:].split(".")[0]) >= LIVING_FROM or line_of(version) in LIVING_SINCE


def first_stamp(line) -> str:
    """A living line's first stamp: `vN.0`, or the stamp it turned living at."""
    return LIVING_SINCE.get(line, f"{line}.0")


def history(tag, line) -> bool:
    """Whether a date tag is frozen history of a line that turned living
    (a tag up to its FROZEN_UNTIL): it froze its version under the old
    rule, and the living stamp of that version is a new pair on a later
    commit."""
    m, last = DATE_TAG.fullmatch(tag), FROZEN_UNTIL.get(line)
    return m is not None and last is not None and (m.group(1), int(m.group(2) or 1)) <= (last, 1)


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
    """The tag that names the version, or None while it is a draft. A
    living stamp is its named tag, or a draft until it is made: history
    that named the same version froze another directory."""
    if living(version) and "." in version:
        return version if git_ok("cat-file", "-t", f"refs/tags/{version}") is not None else None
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


def conformant(repo: pathlib.Path, app_tag: str, version, source=None):
    """(ok, note): the release's tree, run by the version's canonical script."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="tehas-reference-"))
    work = tmp / "tree"
    try:
        git("worktree", "add", "--detach", str(work), app_tag, cwd=repo)
        script = tmp / "architecture.py"
        source = source or script_source(version, False)
        script.write_text(git("show", f"{source}:tools/architecture.py", cwd=ROOT), encoding="utf-8")
        out = subprocess.run([sys.executable, "-I", str(script), "--root", str(work)],
                             cwd=ROOT, capture_output=True, text=True)
        tail = (out.stdout + out.stderr).strip().splitlines()
        return out.returncode == 0, (tail[-1] if tail else "no output")
    finally:
        git_ok("worktree", "remove", "--force", str(work), cwd=repo)
        shutil.rmtree(tmp, ignore_errors=True)


def round_lines(repos, only=None, source=None):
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
            ok, note = conformant(repo, tag, version, source if only else None)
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


def changelog_notes(version, rev=None):
    """The version's CHANGELOG.md section, on disk or at `rev`: the notes
    between the stamped standards, or None when it has none."""
    text = git("show", f"{rev}:CHANGELOG.md") if rev else (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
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
        bad.append(f"{version}: a living line is stamped as vN.M, its first stamp is {first_stamp(version)}")
    elif living(version) and rank_of(version) < rank_of(first_stamp(line_of(version))):
        bad.append(f"{version}: below {line_of(version)}'s first stamp {first_stamp(line_of(version))}; "
                   f"what came before it is frozen history, never restamped")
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
            if living(version) and history(tag, line_of(version)):
                continue  # frozen history keeps its tag; the living stamp is a new pair beside it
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

    if living(a.command) and VERSION.fullmatch(a.command) and \
            git_ok("rev-parse", "--verify", "--quiet", f"refs/tags/{a.command}^{{commit}}"):
        return verify_stamp(a.command, repos, a.dry_run)
    bad = preflight(a.command) + self_check()
    for line in bad:
        print(line, file=sys.stderr)
    if bad:
        print(f"{len(bad)} failure(s); the version is not tagged")
        return 1
    lines, bad, for_version = round_lines(repos, only=a.command, source="HEAD")
    for line in lines:
        print(line)
    clean = not bad
    note = round_note(a.command, None, clean, for_version)
    if not living(a.command):
        # frozen history takes no new unverified tags: its date tag is the
        # only tag it has, and a date tag says the references held
        if not clean:
            print("not tagged: a date tag is made only by a clean round, and this round was not clean",
                  file=sys.stderr)
            return 1
        tag = new_tag()
        if a.dry_run:
            print(f"dry run: would tag {tag} for {a.command}, verified")
            return 0
        make_tag(tag, f"tehas-standard {a.command}", note, "HEAD")
        print(f"tagged {tag}: tehas-standard {a.command}, verified")
        return 0
    head = line_of(a.command)
    if clean and not head_reaches(head, "HEAD"):
        return 1
    if a.dry_run:
        print(f"dry run: would name {a.command}" + (f", verified: with the date tag {new_tag()} and the head {head}"
                                                     if clean else ", not verified: no date tag, the head stays"))
        return 0
    make_tag(a.command, f"tehas-standard {a.command}", note, "HEAD")
    print(f"named {a.command}: tehas-standard {a.command}, " + ("verified" if clean else "not verified"))
    if clean:
        verified(a.command, note, "HEAD")
    else:
        print(f"no date tag and the head {head} stays: the round was not clean; once the references "
              f"release at {a.command}, run scripts/tag.py {a.command} again", file=sys.stderr)
    return 0


def round_note(version, rev, clean, for_version) -> str:
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    return f"{changelog_notes(version, rev)}\n\nReferences at {today} UTC: " \
           f"{'conformant' if clean else 'NOT VERIFIED'}\n" + "\n".join(for_version) + "\n"


def make_tag(name, subject, note, rev, force=False):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="tehas-stamp-"))
    try:
        message = tmp / "tag-message"
        message.write_text(f"{subject}\n\n{note}", encoding="utf-8")
        git("tag", *(["-f"] if force else []), "-a", "-F", str(message), name, rev)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def head_reaches(head, rev) -> bool:
    """The head only moves forward: its commit must be an ancestor of `rev`."""
    old = (git_ok("rev-parse", "--verify", "--quiet", f"refs/tags/{head}^{{commit}}") or "").strip()
    if old and git_ok("merge-base", "--is-ancestor", old, rev) is None:
        print(f"the head {head} does not reach {rev}; the head only moves forward onto a verified stamp",
              file=sys.stderr)
        return False
    return True


def verified(version, note, rev):
    """A clean round's marks: the date tag on the stamp's commit, the one
    tag that says the references held, and the line's head onto it."""
    tag, head = new_tag(), line_of(version)
    make_tag(tag, f"tehas-standard {version}", note, rev)
    make_tag(head, f"tehas-standard {head} head at {version}", note, rev, force=True)
    print(f"verified {version}: the date tag {tag} on its commit, and the head {head} now sits at it")


def verify_stamp(version, repos, dry_run) -> int:
    """A named stamp made before its references held: a clean round now
    adds its date tag and moves the head; a round that is not clean
    changes nothing."""
    rev = f"refs/tags/{version}"
    commit = git("rev-parse", f"{rev}^{{commit}}").strip()
    for tag in git("tag", "--list").split():
        if DATE_TAG.fullmatch(tag) and (git_ok("rev-parse", f"refs/tags/{tag}^{{commit}}") or "").strip() == commit:
            print(f"{version} is verified already: the date tag {tag} is on its commit", file=sys.stderr)
            return 1
    head = line_of(version)
    m = HEAD_AT.fullmatch((git_ok("for-each-ref", "--format=%(contents:subject)", f"refs/tags/{head}")
                           or "").strip())
    if m and rank_of(m[2]) >= rank_of(version):
        print(f"the head {head} is at {m[2]} already; the head only moves forward", file=sys.stderr)
        return 1
    lines, bad, for_version = round_lines(repos, only=version, source=rev)
    for line in lines:
        print(line)
    if bad:
        for line in bad:
            print(line, file=sys.stderr)
        print(f"{version} stays not verified: no date tag, the head {head} stays")
        return 1
    if not head_reaches(head, commit):
        return 1
    if dry_run:
        print(f"dry run: would verify {version}: the date tag {new_tag()} and the head {head}")
        return 0
    verified(version, round_note(version, rev, True, for_version), commit)
    return 0

if __name__ == "__main__":
    sys.exit(main())
