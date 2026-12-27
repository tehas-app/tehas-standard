#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Move a repository to `.tehas/`, and take a tehas-standard version.

    dot_tehas.py migrate --version VERSION [--stamp STAMP] [--root DIR] [--from URL] [--ref REF]
    dot_tehas.py sync    --version VERSION [--stamp STAMP] [--root DIR] [--from URL] [--ref REF]
    dot_tehas.py check                 [--root DIR] [--from URL]

`migrate` makes the pull request that moves a repository from the root
files to `.tehas/` (coding standard v2.1 §4):

1. `git mv` of `tehas.toml` to `.tehas/tehas.toml` and of
   `architecture.toml` to `.tehas/architecture.toml`.
2. Each check whose id a library of the standard defines, with the same
   `rule` and the same keys that decide what is counted (`pattern` or
   `standard`, `mode`, `comment`, `start`, `end`), loses those keys and its
   `what`: the library's definition takes their place. A check of a
   library's id with another definition stops the run; nothing is written.
   The checks are edited as text, so comments and order stay, and the
   result is read back: every check must merge to what it was, `what`
   aside.
3. The libraries the repository then uses are vendored, as
   `.tehas/checks/<profile>.toml`, and so are the standard's scripts the
   repository runs: each of `tools/architecture.py`,
   `tools/architecture_test.py`, `tools/api_changes.py` and
   `tools/api_changes_test.py` that `scripts/` already holds and that a CI
   workflow or `scripts/verify.sh` names. Only those.
   A repository with an oracle (`prototype/oracle/oracle.config.js`,
   coding standard v3 R15) also gets the oracle kit, `tools/oracle/kit/`,
   as `prototype/oracle/kit/`, each file checked against the standard's
   `tools/oracle.sha256` first, when the standard at VERSION has the kit.
4. The pointer names VERSION and pins each vendored file's sha256
   (`[checks]`, `[sha256]`).
5. The known mentions of the old paths are rewritten (`AGENTS.md`, the
   architecture docs, the CI workflows, `scripts/verify.sh`,
   `scripts/check-generic.sh`), and `AGENTS.md`'s first naming of the
   standard says VERSION.

`sync` takes another version: it copies each file `[sha256]` pins from
that version, byte for byte, and rewrites the version and the hashes. The
oracle kit is taken whole: the files the version's `tools/oracle.sha256`
lists are written and pinned, and a kit file it no longer lists is
removed. A repository with an oracle and no kit yet gets it the same way. A
check whose library pattern changed is then a changed scope: re-measure and
write each moved `max` with a why naming the version (v2.1 §4.4).

`check` answers one question: where does the pointer stand against its
line? A follower (below) is in step when the scripts it vendors are the
head's; it exits 1 naming the `sync` that takes them. A frozen pointer
says where it is frozen and names a newer stamp when there is one; it
exits 0, since a freeze is on purpose.

From `v3` a major is a living line. Its stamps are date tags,
`2026-12-05` (`.2` and up the same day), their subject naming the version
("tehas-standard v3.2"); the line's head `vN` sits on the latest, its
subject "tehas-standard v3 head at 2026-12-05". A pointer names the line:

    [standard]
    url = "https://github.com/tehas-app/tehas-standard"
    version = "v3"            # follows the line: the latest stamp
    # stamp = "2026-12-05"    # optional: freezes the repository there

`--version v3` makes a FOLLOWER: the pointer names the line and records
no stamp, and the architecture script resolves the line's head at each
run and reads the check libraries from it. So a follower vendors no
library: `[checks] profiles` names the libraries it uses, `[sha256]` pins
only the scripts it runs (and the oracle kit), taken from the head, and
`AGENTS.md` links the head, `tehas-standard/tree/v3/v3`.

`--version v3 --stamp 2026-12-05` FREEZES the repository at that stamp:
the pointer records `stamp`, the libraries are vendored from the stamp's
tree and pinned, so its runs read nothing from the network, and
`AGENTS.md` links `tehas-standard/tree/2026-12-05/v3`. The named stamps
made before stamps were dates, `v3.0` and `v3.1`, are taken the same way
(`--stamp v3.1`), or as a version of their own (`--version v3.1`, frozen,
no `stamp` key), as before.

A frozen version (below `v3`: v1, and v2 and v2.1 as their history tags
hold them) writes no `stamp` key and resolves as it always did. `v2`
turned living from its stamp `v2.1`, and a `v2` pointer with no stamp
stays the frozen `v2` of the date tag `2026-11-26`: so `--version v2`
freezes at the head, writing its stamp, and `--stamp` names another.

Both read tehas-standard at `--ref` (default `refs/tags/VERSION`; a bare
line defaults to its head tag, a `--stamp` to that stamp's tag) from
`--from` (default the public standard): one shallow `git fetch` into a
temporary repository, with no token. A version's tag is its tag date, not
its name: a version tagged on 2026-12-03 is taken with
`--ref refs/tags/2026-12-03` (VERSION still names the directory and the
pointer). Both end by running the vendored
`scripts/architecture.py --force` and exit with its code. The output is
deterministic: the same repository, version and standard give the same
files, so a pull request is made again on a newer tip instead of resolving
conflicts by hand. Needs python3 (3.11 or later) and git.
"""
# tehas-standard v2.1

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import tomllib

STANDARD_URL = "https://github.com/tehas-app/tehas-standard"
LIVING_FROM = 3  # majors from here are born living lines, first stamp vN.0
                 # (proposals/v4-living-line.md §8, revised by the owner
                 # 2026-12-04: the living line begins with v3)
LIVING_SINCE = {"v2": "v2.1"}  # earlier majors ruled living on 2026-12-03, each
                               # with its first living stamp; a pointer at the
                               # bare major with no stamp is its frozen history
DOT = ".tehas"
POINTER, CONFIG = "tehas.toml", "architecture.toml"
LIBRARY_DIR = f"{DOT}/checks"
SCRIPTS = ("architecture.py", "architecture_test.py", "api_changes.py", "api_changes_test.py")
RUNNERS = (".github/workflows", "scripts/verify.sh")
ORACLE = "prototype/oracle"
KIT = f"{ORACLE}/kit"
KIT_CONFIG = f"{ORACLE}/oracle.config.js"
KIT_LIST = "tools/oracle.sha256"
KIT_HASHES = f"{ORACLE}/kit.sha256"
KIT_NAME = r"[A-Za-z0-9_-][A-Za-z0-9_.-]*"
JIGS = f"{DOT}/jigs"  # the repository's jigs (repository.md §10)
JIG_PROGRAM = f"{JIGS}/program.toml"  # the tehas-jig the stamp's jigs need
KIT_LINE = re.compile(rf"([0-9a-f]{{64}})  kit/({KIT_NAME})")
COUNTED = ("pattern", "standard", "mode", "comment", "start", "end")
DEFINED = ("rule", "what") + COUNTED
MENTIONS = ("AGENTS.md", "docs/architecture.md", "docs/architecture-review.md",
            "docs/architecture-rubric.md", "scripts/verify.sh", "scripts/check-generic.sh")
VERSION = re.compile(r"(?:v|std)[1-9][0-9]*(\.[0-9][0-9]*)?")  # a living line's first stamp is vN.0
STD_FROM = 4  # majors from here are named stdN, never vN; std2 and std3 are v2 and v3
STAMP_TAG = re.compile(r"v([1-9][0-9]*)\.([0-9][0-9]*)")  # a named stamp, made before stamps were dates
DATE_TAG = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})(?:\.([2-9]|[1-9][0-9]+))?")  # a stamp: its date
HEAD_AT = re.compile(r"tehas-standard ((?:v|std)[1-9][0-9]*) head at (\S+)")
KEY = re.compile(r"^\s*([A-Za-z0-9_-]+)\s*=")
HEADER = re.compile(r"^\s*\[")
TABLE = re.compile(r"^\s*(\[\[?)\s*([A-Za-z0-9_.-]+)\s*(\]\]?)\s*(#.*)?$")


class Refused(Exception):
    pass


def git(*args, cwd, data=False):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True)
    if r.returncode != 0:
        raise Refused(f"git {' '.join(args)}: {r.stderr.decode('utf-8', 'replace').strip() or 'failed'}")
    return r.stdout if data else r.stdout.decode("utf-8")


class Standard:
    """tehas-standard at one commit, fetched once into a temporary repository."""

    def __init__(self, source, ref):
        self.tmp = tempfile.TemporaryDirectory()
        git("init", "-q", "--bare", self.tmp.name, cwd=".")
        git("fetch", "-q", "--depth", "1", source, ref, cwd=self.tmp.name)
        self.commit = git("rev-parse", "FETCH_HEAD^{commit}", cwd=self.tmp.name).strip()
        self.object = git("rev-parse", "FETCH_HEAD", cwd=self.tmp.name).strip()
        self.ref = ref

    def subject(self):
        """The fetched annotated tag's subject, or None for anything else."""
        if git("cat-file", "-t", self.object, cwd=self.tmp.name).strip() != "tag":
            return None
        body = git("cat-file", "tag", self.object, cwd=self.tmp.name).split("\n\n", 1)
        return body[1].split("\n", 1)[0].strip() if len(body) > 1 else ""

    @property
    def tag(self):
        """The fetched ref's name: the date tag, or main for anything else."""
        return self.ref[len("refs/tags/"):] if self.ref.startswith("refs/tags/") else "main"

    def read(self, path):
        """The bytes of `path` at the commit, or None."""
        r = subprocess.run(["git", "show", f"{self.commit}:{path}"], cwd=self.tmp.name, capture_output=True)
        return r.stdout if r.returncode == 0 else None

    def files(self, folder):
        """Every file under `folder` at the commit, relative to it."""
        r = subprocess.run(["git", "ls-tree", "-r", "--name-only", self.commit, "--", f"{folder}/"],
                           cwd=self.tmp.name, capture_output=True)
        if r.returncode != 0:
            return []
        return [f[len(folder) + 1:] for f in r.stdout.decode("utf-8").splitlines() if f.startswith(f"{folder}/")]

    def profiles(self, version):
        out = git("ls-tree", "--name-only", f"{self.commit}:{version}/checks", cwd=self.tmp.name)
        return sorted(n[:-5] for n in out.split() if n.endswith(".toml"))


def living(version):
    """Whether a version belongs to a living line: a major from LIVING_FROM,
    or one of LIVING_SINCE. `vN` names the line, `vN.M` one of its stamps;
    the line's directory is `vN/` for both (`stdN/` from std4)."""
    return rank(version)[0] >= LIVING_FROM or line_name(version) in LIVING_SINCE


def first_stamp(line):
    """A living line's first stamp: `vN.0`, or the stamp it turned living at."""
    return LIVING_SINCE.get(line, f"{line}.0")


def rank(version):
    return tuple(int(n) for n in version.removeprefix("std").removeprefix("v").split("."))


def line_name(version):
    """The major a version belongs to: `v3` for `v3.2`, `std4` for `std4.1`."""
    return version.split(".")[0]


def named(version):
    """A version as the standard keeps it: `std2` and `std3` are `v2` and
    `v3`, the same lines; from std4 a major is `stdN`, and `v4` or later
    is refused naming the `stdN` to write."""
    m = re.fullmatch(r"(v|std)([1-9][0-9]*)(\..*)?", version or "")
    if m and m.group(1) == "v" and int(m.group(2)) >= STD_FROM:
        raise Refused(f"{version}: from std{STD_FROM} a major is named stdN; write std{version[1:]}")
    if m and m.group(1) == "std" and int(m.group(2)) < STD_FROM:
        if int(m.group(2)) not in (2, 3):
            raise Refused(f"{version}: not a version of tehas-standard")
        return "v" + version[3:]
    return version


def line_of(version):
    """The line's directory: `std4` for `std4` and `std4.2`, `v3` for
    `v3.1`; the version itself for a frozen one (`v2.1`)."""
    return line_name(version) if living(version) else version


def tags_at(source):
    """The source's tags as {ref: commit}, annotated tags peeled to their
    commit: one `git ls-remote` of all refs (the standard is small), no
    fetch, no token."""
    r = subprocess.run(["git", "ls-remote", source], capture_output=True)
    if r.returncode != 0:
        raise Refused(f"git ls-remote {source}: "
                      f"{r.stderr.decode('utf-8', 'replace').strip() or 'failed'}")
    out = {}
    for line in r.stdout.decode("utf-8").splitlines():
        commit, _, ref = line.partition("\t")
        if ref.endswith("^{}"):
            out[ref[:-3]] = commit
        else:
            out.setdefault(ref, commit)
    return out


def date_rank(tag):
    """A date tag's place in the order: 2026-12-05 < 2026-12-05.2 < 2026-12-06."""
    m = DATE_TAG.fullmatch(tag)
    return (m[1], int(m[2] or 1))


def head_stamp(source, line):
    """A living line's head as (stamp, the standard at the head): the head
    tag `vN` is fetched, and its subject, "tehas-standard vN head at
    <stamp>", names the stamp, a date tag (or, from before stamps were
    dates, a named one) on the same commit. Resolution reads the head,
    never a scan of the date tags."""
    refs = tags_at(source)
    head = refs.get(f"refs/tags/{line}")
    if head is None:
        raise Refused(f"{line} has no head tag: the line has no stamp yet (scripts/tag.py makes the first "
                      f"and puts the head on it); until then take a stamp with --stamp")
    standard = Standard(source, f"refs/tags/{line}")
    m = HEAD_AT.fullmatch(standard.subject() or "")
    if not m or m[1] != line:
        raise Refused(f"{line}: the head tag's subject must read \"tehas-standard {line} head at <stamp>\"")
    stamp = m[2]
    if not (DATE_TAG.fullmatch(stamp) or (STAMP_TAG.fullmatch(stamp) and line_of(stamp) == line)):
        raise Refused(f"{line}: the head names {stamp}, which is not a stamp of the line")
    if refs.get(f"refs/tags/{stamp}") != standard.commit:
        raise Refused(f"{line}: the head names {stamp}, and that tag is not on the head's commit; "
                      f"the head sits on a stamp")
    return stamp, standard


def stamp_of(source, line, stamp, ref=None):
    """The standard at a stamp of the line, to freeze at: a date tag whose
    subject names the line, or a named stamp from before stamps were
    dates."""
    if DATE_TAG.fullmatch(stamp):
        pass
    elif STAMP_TAG.fullmatch(stamp) and line_of(stamp) == line:
        if rank(stamp) < rank(first_stamp(line)):
            raise Refused(f"--stamp {stamp}: below {line}'s first stamp {first_stamp(line)}; "
                          f"what came before it is frozen history")
    else:
        raise Refused(f"--stamp {stamp!r}: a stamp of {line}, its date tag such as 2026-12-05")
    standard = Standard(source, ref or f"refs/tags/{stamp}")
    subject = standard.subject()
    if ref is None and (subject is None or not re.search(rf"\btehas-standard {line}(\.[0-9]+)?\b", subject)):
        raise Refused(f"--stamp {stamp}: not an annotated tag naming a version of {line} "
                      f"(its subject: {subject!r})")
    if standard.read(f"{line}/coding.md") is None:
        raise Refused(f"--stamp {stamp}: its tree has no {line}/coding.md")
    return standard


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_of(path, version):
    """Where a vendored file comes from in the standard."""
    if path.startswith(f"{LIBRARY_DIR}/") and path.endswith(".toml"):
        return f"{version}/checks/{path[len(LIBRARY_DIR) + 1:]}"
    if path.startswith("scripts/") and path[len("scripts/"):] in SCRIPTS:
        return f"tools/{path[len('scripts/'):]}"
    if path.startswith(f"{KIT}/") and re.fullmatch(KIT_NAME, path[len(KIT) + 1:]):
        return f"tools/oracle/kit/{path[len(KIT) + 1:]}"
    if path == KIT_HASHES:
        return KIT_LIST
    raise Refused(f"{path}: pinned, and not a file this tool vendors ({LIBRARY_DIR}/<profile>.toml, "
                  f"scripts/{{{','.join(SCRIPTS)}}}, {KIT}/<file>)")


def shared_jigs(root, directory):
    """The jigs `.tehas/jigs/jigs.toml` takes from the line `directory`
    (`source = "std5"`), sorted; a repository's own are not ours."""
    path = os.path.join(root, JIGS, "jigs.toml")
    if not os.path.isfile(path):
        return []
    with open(path, "rb") as f:
        try:
            doc = tomllib.load(f)
        except tomllib.TOMLDecodeError as e:
            raise Refused(f"{JIGS}/jigs.toml: not valid TOML: {e}")
    return sorted(n for n, e in (doc.get("jigs") or {}).items()
                  if isinstance(e, dict) and e.get("source") == directory)


def jigs_of(standard, directory, names, version):
    """The standard's jigs `names` and the program file, {vendored path:
    bytes}, or {} when none is named."""
    if not names:
        return {}
    out = {}
    for n in names:
        files = standard.files(f"{directory}/jigs/{n}")
        if not files:
            raise Refused(f"{JIGS}/jigs.toml: jig {n} comes from {directory}, and the standard at {version} "
                          f"has no {directory}/jigs/{n}/")
        for f in files:
            out[f"{JIGS}/{n}/{f}"] = standard.read(f"{directory}/jigs/{n}/{f}")
    program = standard.read(f"{directory}/jigs/program.toml")
    if program is None:
        raise Refused(f"the standard at {version} has no {directory}/jigs/program.toml")
    out[JIG_PROGRAM] = program
    return out


def kit_folder(root, paths):
    """Refuses, before anything is written, a kit that would leave its
    folder: a symlink on the way to `prototype/oracle/kit/` or in it, a kit
    path that names anything but a file directly in it or the kit's hash
    list beside it, or a file in `kit/` that none of `paths` names (no file
    is left there unpinned). The product's own files beside `kit/` are
    never written or removed."""
    for d in ("prototype", ORACLE, KIT):
        if os.path.islink(os.path.join(root, d)):
            raise Refused(f"{d}: a symlink; the oracle kit is vendored into a folder of the repository itself")
    for p in paths:
        if p != KIT_HASHES and not (p.startswith(f"{KIT}/") and re.fullmatch(KIT_NAME, p[len(KIT) + 1:])):
            raise Refused(f"{p}: not a file directly in {KIT}/")
        if os.path.islink(os.path.join(root, p)):
            raise Refused(f"{p}: a symlink; a vendored file is the file itself")
    folder = os.path.join(root, KIT)
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            if f"{KIT}/{name}" not in paths:
                raise Refused(f"{KIT}/{name}: in the kit folder, and the standard's kit does not list it; "
                              f"move it out of {KIT}/ first")


def kit_of(standard, version):
    """The oracle kit at the commit, {vendored path: bytes}, or None when the
    standard has none. Each file must have the sha256 `tools/oracle.sha256`
    lists for it there."""
    listing = standard.read(KIT_LIST)
    if listing is None:
        return None
    out = {}
    for line in listing.decode("utf-8").splitlines():
        m = KIT_LINE.fullmatch(line)
        if not m:
            raise Refused(f"{KIT_LIST} at {version}: {line!r} is not a line `<sha256>  kit/<file>`")
        data = standard.read(f"tools/oracle/kit/{m[2]}")
        if data is None or sha(data) != m[1]:
            raise Refused(f"tools/oracle/kit/{m[2]} at {version}: missing, or not the sha256 {KIT_LIST} lists")
        out[f"{KIT}/{m[2]}"] = data
    if not out:
        raise Refused(f"{KIT_LIST} at {version}: lists no file")
    # The list itself, beside the kit, for the kit's own self-check.
    out[KIT_HASHES] = listing
    return out


def read(root, path):
    try:
        with open(os.path.join(root, path), encoding="utf-8", newline="") as f:
            return f.read()
    except UnicodeDecodeError:
        raise Refused(f"{path}: not UTF-8; this tool rewrites text it can read") from None


def plain(root, path):
    """Refuses a path this tool would write or remove unless it is plain:
    relative, with no empty, `.` or `..` part, and with no symlink on the
    way to it or at it. A pointer names its pinned files, and a name that
    climbs out of its folder, or a folder that is a link, would have the
    tool write or remove what is not the repository's vendored file."""
    parts = path.split("/")
    if os.path.isabs(path) or "\\" in path or any(part in ("", ".", "..") for part in parts):
        raise Refused(f"{path}: not a plain path inside the repository")
    at = root
    for i, part in enumerate(parts):
        at = os.path.join(at, part)
        if os.path.islink(at):
            raise Refused(f"{'/'.join(parts[:i + 1])}: a symlink; a vendored file is the file itself")


def read_bytes(root, path):
    with open(os.path.join(root, path), "rb") as f:
        return f.read()


def write(root, path, text):
    plain(root, path)
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as f:
        f.write(text if isinstance(text, bytes) else text.encode("utf-8"))


def blocks(text):
    """The text as [header line index or None, [lines]] blocks, one per table."""
    out, cur = [], [None, []]
    for line in text.split("\n"):
        m = TABLE.match(line)
        if m or HEADER.match(line):
            out.append(cur)
            cur = [f"{m.group(1)}{m.group(2)}{m.group(3)}" if m else line.strip(), []]
        cur[1].append(line)
    out.append(cur)
    return out


def without_keys(lines, keys):
    """`lines` of one table without the key-value pairs named, each pair
    from its key line to the line before the next key, header, blank line
    or comment. The caller checks the result by reading it back."""
    out, skipping = [], False
    for line in lines:
        m = KEY.match(line)
        if m:
            skipping = m.group(1) in keys
        elif HEADER.match(line) or not line.strip() or line.lstrip().startswith("#"):
            skipping = False
        if not skipping:
            out.append(line)
    return out


def split(text, defs, where):
    """(the configuration's text with the library definitions taken out,
    the ids taken), or Refused naming each check of a library's id whose
    definition differs."""
    doc = tomllib.loads(text)
    problems, taken = [], []
    for n, c in enumerate(doc.get("check", []), 1):
        if not isinstance(c.get("id"), str):
            raise Refused(f"{where}: check {n} has no id; fix the configuration first")
        d = defs.get(c.get("id"))
        if d is None:
            continue
        differ = [k for k in ("rule",) + COUNTED if c.get(k) != d.get(k)]
        if differ:
            problems.append(f"{where}: check {c['id']}: the library defines it, and {', '.join(differ)} differ. "
                            f"Give the check an id of its own, or take the library's definition and re-measure")
        else:
            taken.append(c["id"])
    if problems:
        raise Refused("\n".join(problems))
    out, ids = [], iter(c.get("id") for c in doc.get("check", []))
    for header, lines in blocks(text):
        if header == "[[check]]":
            cid = next(ids)
            if cid in taken:
                lines = [lines[0]] + without_keys(lines[1:], DEFINED)
        out += lines
    result = "\n".join(out)
    try:
        after = {c.get("id"): c for c in tomllib.loads(result).get("check", [])}
    except tomllib.TOMLDecodeError as e:
        raise Refused(f"{where}: taking the library's keys out left text that is not TOML ({e}); split it by hand")
    for c in doc.get("check", []):
        want = {k: v for k, v in c.items() if not (c["id"] in taken and k in DEFINED)}
        if after.get(c["id"]) != want:
            raise Refused(f"{where}: check {c['id']}: taking the library's keys out changed it; split it by hand")
    return result, taken


def pointer_text(text, version, profiles, sums, stamp=None, synced=None):
    """The pointer with `[standard] version` set (and `stamp`, the stamp a
    line pointer resolved to; None takes an old one out), and `[checks]`,
    `[sha256]` written last, in a fixed order. `synced` is the stamp a
    follower's files are from."""
    out, done = [], False
    for header, lines in blocks(text):
        if header in ("[checks]", "[sha256]"):
            continue
        for line in lines:
            m = KEY.match(line)
            if header == "[standard]" and m and m.group(1) == "stamp":
                continue  # written beside the version, or taken out
            if header == "[standard]" and m and m.group(1) == "version":
                line, done = f'version = "{version}"', True
                if stamp is not None:
                    out.append(line)
                    line = f'stamp = "{stamp}"'
            out.append(line)
    if not done:
        raise Refused(f"{POINTER}: no [standard] version to set")
    body = "\n".join(out).rstrip("\n")
    pin = ["", "[checks]", "# What this repository vendors from the standard at this version, and",
           "# each file's sha256 (coding standard v2.1 section 4.3). Written by",
           "# tehas-standard's tools/dot_tehas.py; never edited by hand.",
           "profiles = [" + ", ".join(f'"{p}"' for p in profiles) + "]"]
    pin += [f'synced = "{synced}"'] if synced else []
    pin += ["", "[sha256]"]
    pin += [f'"{p}" = "{sums[p]}"' for p in sorted(sums)]
    return body + "\n" + "\n".join(pin) + "\n"


def comment_mentions(text):
    """mentions() in TOML comment lines only, so no value of a check changes
    after the read-back."""
    return "\n".join(mentions(l) if l.lstrip().startswith("#") else l for l in text.split("\n"))


def mentions(text):
    text = re.sub(r"(?<![\w./-])architecture\.toml\b", f"{DOT}/architecture.toml", text)
    return re.sub(r"(?<![\w./-])tehas\.toml\b", f"{DOT}/tehas.toml", text)


def agents(text, version, tag, directory):
    """AGENTS.md's first naming of the standard, and its link: the frozen tag
    tree of the stamp the pointer names, `tehas-standard/tree/<stamp>/<line>`.
    For a frozen version the tag is its tag and the directory is the version;
    for a line it is the stamp the pointer resolved to and the line's
    directory, so a link never names a ref that does not exist."""
    text = re.sub(r"tehas-standard (?:v|std)[0-9]+(\.[0-9]+)?", f"tehas-standard {version}", text, count=1)
    # the directory is a version's name, so punctuation after the link
    # (a comma, a full stop, a closing parenthesis) stays (issue 77)
    return re.sub(r"(tehas-standard/tree/)[^/\s]+/(?:v|std)[0-9]+(?:\.[0-9]+)?", rf"\g<1>{tag}/{directory}", text, count=1)


def tracked(root):
    return set(p for p in git("ls-files", "-z", cwd=root).split("\0") if p)


def runs(root, files, name):
    """Whether a CI workflow or scripts/verify.sh names scripts/<name>."""
    for p in sorted(files):
        if p.startswith(RUNNERS[0] + "/") or p == RUNNERS[1]:
            if f"scripts/{name}" in read(root, p):
                return True
    return False


def defs_of(standard, version, profiles):
    out = {}
    for p in profiles:
        data = standard.read(f"{version}/checks/{p}.toml")
        for c in tomllib.loads(data.decode("utf-8")).get("check", []):
            if c["id"] in out:
                raise Refused(f"{version}/checks/{p}.toml: check {c['id']} is defined by "
                              f"{version}/checks/{out[c['id']]['profile']}.toml too")
            out[c["id"]] = dict(c, profile=p)
    return out


def synced_at(root, standard, follow, taken):
    """The stamp to record for a follower's files, or None where the script
    that reads the pointer does not know the key and would refuse it: the
    line's own, or one that the repository keeps by hand."""
    here = "scripts/architecture.py"
    script = standard.read("tools/architecture.py") if here in taken or here not in tracked(root) else read_bytes(root, here)
    return follow if follow and b'"synced"' in (script or b"") else None


def link_tag(version, standard, stamp, follow):
    """The ref AGENTS.md links: the head tag for a follower, else the stamp
    or the fetched tag."""
    return version if follow else (stamp or standard.tag)


def migrate(root, version, standard, directory, stamp, follow=False):
    files = tracked(root)
    for name in (POINTER, CONFIG):
        if f"{DOT}/{name}" in files:
            raise Refused(f"{DOT}/{name} is here already; take a version with `sync`")
        if name not in files:
            raise Refused(f"{name}: not tracked at the root; nothing to move")
    if standard.read(f"{directory}/coding.md") is None:
        raise Refused(f"the standard at {standard.commit[:12]} has no {directory}/")
    defs = defs_of(standard, directory, standard.profiles(directory))
    config, taken = split(read(root, CONFIG), defs, CONFIG)
    used = sorted({defs[i]["profile"] for i in taken})
    # a follower reads the libraries from the line's head at each run
    vendored = {} if follow else {f"{LIBRARY_DIR}/{p}.toml": standard.read(f"{directory}/checks/{p}.toml")
                                  for p in used}
    for name in SCRIPTS:
        if f"scripts/{name}" in files and runs(root, files, name):
            data = standard.read(f"tools/{name}")
            if data is None:
                raise Refused(f"scripts/{name}: runs here, and the standard at {version} has no tools/{name}")
            vendored[f"scripts/{name}"] = data
    if KIT_CONFIG in files:
        kit = kit_of(standard, version) or {}
        kit_folder(root, set(kit))
        vendored.update(kit)
    pointer = read(root, POINTER)
    # Everything is read and checked before the first move, so a run that
    # is refused leaves the repository as it was.
    for name in (POINTER, CONFIG):
        if os.path.lexists(os.path.join(root, DOT, name)):
            raise Refused(f"{DOT}/{name}: here already and not tracked; move it away first")
    for path in (f"{DOT}/{POINTER}", f"{DOT}/{CONFIG}", *vendored):
        plain(root, path)
    rewritten = {}
    for path in sorted(files):
        if path in MENTIONS or (path.startswith(".github/workflows/") and path.endswith((".yml", ".yaml"))):
            if path in vendored:
                continue
            text = read(root, path)
            new = mentions(text)
            if path == "AGENTS.md":
                new = agents(new, version, link_tag(version, standard, stamp, follow), directory)
            if new != text:
                plain(root, path)
                rewritten[path] = new
    os.makedirs(os.path.join(root, DOT), exist_ok=True)
    git("mv", POINTER, f"{DOT}/{POINTER}", cwd=root)
    git("mv", CONFIG, f"{DOT}/{CONFIG}", cwd=root)
    write(root, f"{DOT}/{CONFIG}", comment_mentions(config))
    for path, data in vendored.items():
        write(root, path, data)
    write(root, f"{DOT}/{POINTER}", pointer_text(comment_mentions(pointer), version, used,
                                                 {p: sha(d) for p, d in vendored.items()}, stamp,
                                                 synced_at(root, standard, follow, vendored)))
    changed = [f"{DOT}/{POINTER}", f"{DOT}/{CONFIG}", *sorted(vendored), *sorted(rewritten)]
    for path, new in sorted(rewritten.items()):
        write(root, path, new)
    git("add", "--", *changed, cwd=root)
    return taken, sorted(vendored)


def sync(root, version, standard, directory, stamp, follow=False):
    path = f"{DOT}/{POINTER}"
    if not os.path.isfile(os.path.join(root, path)):
        raise Refused(f"{path}: not here; move the repository with `migrate` first")
    text = read(root, path)
    doc = tomllib.loads(text)
    sums = doc.get("sha256", {})
    profiles = doc.get("checks", {}).get("profiles", [])
    pinned_kit = sorted(p for p in sums if p.startswith(f"{ORACLE}/"))
    kit = None
    if pinned_kit or KIT_CONFIG in tracked(root):
        kit = kit_of(standard, version)
        if kit is None and pinned_kit:
            raise Refused(f"{pinned_kit[0]}: pinned, and the standard at {version} has no {KIT_LIST}")
        kit_folder(root, {*pinned_kit, *(kit or {})})
    for p in sorted(sums):
        plain(root, p)
    # the files to take: the pinned scripts, and the libraries unless the
    # repository follows the line (it then reads them from the head)
    libs = {f"{LIBRARY_DIR}/{p}.toml" for p in profiles}
    wanted = {p for p in sums if not p.startswith(f"{ORACLE}/") and not p.startswith(f"{JIGS}/") and p not in libs}
    if not follow:
        wanted |= libs
    # Every file is read from the standard and every path checked before
    # the first write, so a run that is refused has written nothing.
    take = {}
    for p in sorted(wanted):
        data = standard.read(source_of(p, directory))
        if data is None:
            raise Refused(f"{p}: the standard at {version} has no {source_of(p, directory)}")
        take[p] = data
    take.update(kit or {})
    # the standard's jigs (repository.md §10): a frozen repository vendors
    # and pins them, a follower reads them from the line and keeps none
    pinned_jigs = sorted(p for p in sums if p.startswith(f"{JIGS}/"))
    if not follow:
        take.update(jigs_of(standard, directory, shared_jigs(root, directory), version))
    gone = [p for p in sorted({*pinned_kit, *pinned_jigs, *(libs if follow else ())}) if p not in take]
    new_agents = None
    if "AGENTS.md" in tracked(root):
        agents_text = read(root, "AGENTS.md")
        new_agents = agents(agents_text, version, link_tag(version, standard, stamp, follow), directory)
        if new_agents == agents_text:
            new_agents = None
    for p in (path, *take, *gone, *(["AGENTS.md"] if new_agents is not None else [])):
        plain(root, p)
    new = {}
    for p, data in sorted(take.items()):
        write(root, p, data)
        new[p] = sha(data)
    for p in gone:
        git("rm", "-q", "-f", "--ignore-unmatch", "--", p, cwd=root)
        if os.path.exists(os.path.join(root, p)):
            os.remove(os.path.join(root, p))
    write(root, path, pointer_text(text, version, profiles, new, stamp, synced_at(root, standard, follow, new)))
    changed = [path, *sorted(new)]
    if new_agents is not None:
        write(root, "AGENTS.md", new_agents)
        changed.append("AGENTS.md")
    git("add", "--", *changed, cwd=root)
    return sorted(new)


def follows(version, stamp):
    """Whether a pointer follows its line: a living line named bare, with no
    stamp. A bare `v2` with none is the frozen v2 of history."""
    return living(version) and "." not in version and stamp is None and version not in LIVING_SINCE


def check(root, source):
    """Where the pointer stands against its line. A follower is in step when
    the scripts it vendors are the head's (exit 1 names the sync); a frozen
    pointer says where it is frozen and names a newer stamp (exit 0)."""
    for path in (f"{DOT}/{POINTER}", POINTER):
        if os.path.isfile(os.path.join(root, path)):
            doc = tomllib.loads(read(root, path))
            break
    else:
        raise Refused(f"{DOT}/{POINTER}: not here; nothing to check")
    standard = doc.get("standard") or {}
    version = standard.get("version")
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        raise Refused(f"the pointer names no version this tool knows: {version!r}")
    version = named(version)
    pinned = standard.get("stamp")
    if not living(version) or "." in version or (version in LIVING_SINCE and pinned is None):
        print(f"{version}: a frozen stamp; nothing to follow.")
        return 0
    head, at = head_stamp(source, version)
    if pinned is not None:
        newer = "" if pinned == head else f"; the line's head is {head}: sync --version {version} to follow it"
        print(f"{version} frozen at {pinned}{newer}.")
        return 0
    behind = []
    for p in sorted(doc.get("sha256", {})):
        if p.startswith("scripts/"):
            data = at.read(source_of(p, version))
            mine = os.path.join(root, p)
            if data is None or not os.path.isfile(mine):
                behind.append(p)
                continue
            with open(mine, "rb") as f:
                if sha(f.read()) != sha(data):
                    behind.append(p)
    if not behind:
        print(f"{version} follows the line, head at {head}: in step.")
        return 0
    print(f"{version} follows the line, head at {head}, and {', '.join(behind)} differ from the head's: "
          f"run python3 -I dot_tehas.py sync --version {version} --root {root}", file=sys.stderr)
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=("migrate", "sync", "check"))
    ap.add_argument("--version", help="the standard's version or line, such as v2.1 or std4")
    ap.add_argument("--root", default=".")
    ap.add_argument("--from", dest="source", default=STANDARD_URL, help="where tehas-standard is fetched from")
    ap.add_argument("--stamp", help="freeze a line at this stamp, its date tag such as 2026-12-05")
    ap.add_argument("--ref", help="the commit to read (default refs/tags/VERSION; a bare line takes its head)")
    ap.add_argument("--no-run", action="store_true", help="do not run scripts/architecture.py afterwards")
    a = ap.parse_args(argv)
    try:
        if a.command == "check":
            return check(a.root, a.source)
        if not a.version:
            raise Refused("--version: needed to migrate or sync")
        if not VERSION.fullmatch(a.version):
            raise Refused(f"--version {a.version!r}: a version such as v2.1, or a line such as std4")
        a.version = named(a.version)
        directory = line_of(a.version)
        if living(a.version) and "." in a.version and rank(a.version) < rank(first_stamp(directory)):
            raise Refused(f"--version {a.version}: below {directory}'s first stamp {first_stamp(directory)}; "
                          f"what came before it is frozen history")
        if a.stamp is not None and not (living(a.version) and "." not in a.version):
            raise Refused(f"--stamp goes with a line, such as --version v3; {a.version} is frozen itself")
        stamp, follow = a.stamp, False
        if stamp is not None:
            standard = stamp_of(a.source, directory, stamp, a.ref)
            took = f"{a.version}, frozen at {stamp}"
        elif living(a.version) and "." not in a.version:
            stamp, standard = head_stamp(a.source, a.version)
            if a.ref is not None and Standard(a.source, a.ref).commit != standard.commit:
                raise Refused(f"{a.version}: --ref {a.ref} is not the line's head; a line follows its "
                              f"head (now {stamp}), and a draft on another ref is not taken")
            follow = follows(a.version, None)
            if follow:
                took = f"{a.version}, following the line (head at {stamp})"
                follow, stamp = stamp, None  # what is followed, as it stands now
            else:
                took = f"{a.version}, frozen at {stamp}, the line's head"
        else:
            standard = Standard(a.source, a.ref or f"refs/tags/{a.version}")
            if directory != a.version and (standard.read(f"{a.version}/coding.md") is not None
                                           or standard.read(f"{directory}/coding.md") is None):
                # a stamp of a line that turned living, read where the tree
                # still holds its frozen directory (v2.1/): history, byte
                # for byte; a tree with neither is refused naming its own
                directory = a.version
            took = a.version
        if a.command == "migrate":
            taken, vendored = migrate(a.root, a.version, standard, directory, stamp, follow)
            print(f"Moved to {DOT}/ at {took} ({standard.commit}).")
            print(f"Checks now defined by the library: {', '.join(taken) or 'none'}.")
        else:
            vendored = sync(a.root, a.version, standard, directory, stamp, follow)
            print(f"Took {took} ({standard.commit}).")
        print(f"Vendored: {', '.join(vendored) or 'nothing'}.")
    except (Refused, OSError, tomllib.TOMLDecodeError) as e:
        print(f"dot_tehas: {e}", file=sys.stderr)
        return 2
    sys.stdout.flush()
    if a.no_run:
        return 0
    return subprocess.run([sys.executable, "-I", "scripts/architecture.py", "--force"], cwd=a.root).returncode


if __name__ == "__main__":
    sys.exit(main())
