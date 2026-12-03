#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Tags one version of tehas-standard once its implementations verify.

    scripts/tag.py <version> --repo DIR [--repo DIR ...] [options]

The system's three implementations (the factory, the industry and the
obeya) are the standard's verified implementations: a version is tagged
only when each of them, given as `--repo`, passes against it. This script
is the whole tagging workflow:

1. the working tree is clean, and HEAD's tree holds the complete version
   directory (`<version>/coding.md`);
2. VERSIONS.md holds the version's row and CHANGELOG.md its entry, and no
   tag names the version yet;
3. this repository passes its own check (`scripts/check.py`) and the
   tools' tests;
4. each `--repo` is a git repository whose pointer (`.tehas/tehas.toml`,
   else `tehas.toml` at the root) names this standard; the script prints
   each pointer's line for review, and the major must be the version's;
5. each `--repo` verifies at the version: a pointer already at it runs
   that repository's `scripts/architecture.py` clean; a lagging pointer
   is moved to the version with `tools/dot_tehas.py sync`, read from this
   checkout at `--ref` (default HEAD), which runs the checks itself;
6. the annotated tag is made on HEAD: today's UTC date, `.2` and up for a
   further version tagged the same day, its message naming the version.

`--dry-run` reads and reports only: no sync, no run of a lagging
repository's script, no tag. Exit 0 when the tag stands (or would), 1
otherwise, naming each failure.
"""
import argparse
import datetime
import pathlib
import re
import subprocess
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
STANDARD_URL = "https://github.com/tehas-app/tehas-standard"
VERSION = re.compile(r"v[1-9][0-9]*(\.[0-9]+)?")
DATE_TAG = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})(?:\.([2-9]|[1-9][0-9]+))?")


def git(*args, cwd=ROOT, capture=True):
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=capture, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout or ""


def preflight(version) -> list[str]:
    bad = []
    if git("status", "--porcelain").strip():
        bad.append("the working tree is not clean; commit the version first")
    if not git("ls-tree", "HEAD", "--name-only", f"{version}/coding.md").strip():
        bad.append(f"HEAD holds no {version}/coding.md; commit the complete version directory first")
    if not VERSION.fullmatch(version):
        return [f"{version}: not a version such as v3.1"]
    if not (ROOT / version / "coding.md").is_file():
        bad.append(f"{version}/coding.md: not on disk; the tag freezes a complete directory")
    if not re.search(rf"\b{re.escape(version)}\b", (ROOT / "VERSIONS.md").read_text(encoding="utf-8")):
        bad.append(f"VERSIONS.md: no row for {version}")
    if not re.search(rf"\b{re.escape(version)}\b", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")):
        bad.append(f"CHANGELOG.md: no entry for {version}")
    for tag in git("tag", "--list").split():
        if not DATE_TAG.fullmatch(tag):
            continue
        if re.search(rf"\b{re.escape(version)}\b", git("for-each-ref", f"--format=%(contents)", f"refs/tags/{tag}")):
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


def pointer(repo: pathlib.Path):
    """(the version, the file) of the repository's pointer, or an error."""
    here = repo / ".tehas" / "tehas.toml"
    root = repo / "tehas.toml"
    if here.is_file() and root.is_file():
        raise RuntimeError(f"{repo}: pointers at {here} and {root} at once")
    path = here if here.is_file() else root
    if not path.is_file():
        raise RuntimeError(f"{repo}: no pointer at .tehas/tehas.toml or tehas.toml; "
                           "move it first: tools/dot_tehas.py migrate")
    doc = tomllib.loads(path.read_text(encoding="utf-8"))
    standard = doc.get("standard") or {}
    if standard.get("url") != STANDARD_URL:
        raise RuntimeError(f"{path}: [standard] url is not {STANDARD_URL}")
    version = standard.get("version", "")
    if not VERSION.fullmatch(version):
        raise RuntimeError(f"{path}: [standard] version is {version!r}, not a version such as v3.1")
    return version, path


def verify(repo: pathlib.Path, version, ref, dry_run) -> list[str]:
    """The pointer's major line reviewed, the run at the version, or errors."""
    try:
        git("rev-parse", "--git-dir", cwd=repo)
    except (RuntimeError, OSError) as e:
        return [f"{repo}: {e}"]
    try:
        found, path = pointer(repo)
    except (RuntimeError, tomllib.TOMLDecodeError, OSError) as e:
        return [str(e)]
    print(f"{repo}: pointer {path.relative_to(repo)} at {found}")
    if found.split(".")[0] != version.split(".")[0]:
        return [f"{repo}: its pointer is at {found}, another major than {version}; "
                "a move between majors is the repository's own pull request"]
    script = repo / "scripts" / "architecture.py"
    if found != version:
        if dry_run:
            print(f"  behind {version}: would sync with tools/dot_tehas.py and run its checks")
            return []
        out = subprocess.run([sys.executable, "-I", "tools/dot_tehas.py", "sync", "--version", version,
                              "--from", str(ROOT), "--ref", ref, "--root", str(repo)],
                             cwd=ROOT, capture_output=True, text=True)
        if out.returncode != 0:
            tail = (out.stdout + out.stderr).strip().splitlines()
            return [f"{repo}: sync to {version} failed: " + (tail[-1] if tail else "no output")]
        print(f"  {out.stdout.strip().splitlines()[0]}")
        return []
    if dry_run:
        print(f"  at {version}: would run its scripts/architecture.py")
        return []
    if not script.is_file():
        return [f"{repo}: at {version} with no scripts/architecture.py; sync it once to vendor the script"]
    out = subprocess.run([sys.executable, "-I", "scripts/architecture.py"], cwd=repo,
                         capture_output=True, text=True)
    if out.returncode != 0:
        tail = (out.stdout + out.stderr).strip().splitlines()
        return [f"{repo}: its scripts/architecture.py failed at {version}: " + (tail[-1] if tail else "no output")]
    print(f"  clean at {version}")
    return []


def new_tag() -> str:
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    taken = set()
    for tag in git("tag", "--list").split():
        m = DATE_TAG.fullmatch(tag)
        if m and m.group(1) == today:
            taken.add(int(m.group(2) or 1))
    return today if 1 not in taken else f"{today}.{max(taken) + 1}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("version")
    ap.add_argument("--repo", action="append", required=True, type=pathlib.Path,
                    help="a verified implementation, one flag each (the factory, the industry, the obeya)")
    ap.add_argument("--ref", default="HEAD", help="the commit sync reads this standard at (default HEAD)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    bad = preflight(a.version) + self_check()
    for repo in a.repo:
        bad += verify(repo.resolve(), a.version, a.ref, a.dry_run)
    for line in bad:
        print(line, file=sys.stderr)
    if bad:
        print(f"{len(bad)} failure(s); the version is not tagged")
        print("an implementation that fails a round takes a minor or patch release of "
              "its own up to the version; the tag follows the clean round")
        return 1
    tag = new_tag()
    if a.dry_run:
        print(f"dry run: would tag {tag} for {a.version}")
        return 0
    git("tag", "-a", tag, "-m", f"tehas-standard {a.version}", "HEAD")
    print(f"tagged {tag}: tehas-standard {a.version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
