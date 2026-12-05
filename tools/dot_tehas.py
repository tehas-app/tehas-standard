#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Move a repository to `.tehas/`, and take a tehas-standard version.

    dot_tehas.py migrate --version VERSION [--root DIR] [--from URL] [--ref REF]
    dot_tehas.py sync    --version VERSION [--root DIR] [--from URL] [--ref REF]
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

`check` answers one question for a line pointer: is the stamp it records
the line's head? It reads the head with one `git ls-remote` (no fetch),
prints the resolution, and exits 1 when the recorded stamp is behind the
head, naming the `sync` that closes the drift.

From `v3` a major is a living line: `version = "v3.1"` names a stamp and
is frozen, `version = "v3"` names the line and follows its head, the
latest stamp that passed its round. A line pointer never travels without
its resolution: `migrate` and `sync` write `stamp = "v3.2"` beside the
version, the stamp the line resolved to, and copy from the line's
directory inside that stamp's tree (`v3/checks/...`, taken at tag `v3.2`).
A bare `--version v3` takes the head, resolved by reading the head tag and
the named stamp on the same commit: never a scan of the date tags. A stamp
`--version v3.2` fetches its named tag and writes no `stamp` key: it is
one. A frozen version (below `v3`: v1, and v2 and v2.1 as their history
tags hold them) writes no `stamp` key and resolves as it always did. Until the line's first clean round there is no head:
take a stamp by name, `--version v3.0`.

`v2` turned living on 2026-12-03, from its stamp `v2.1`: `version = "v2"`
with a `stamp` follows the v2 line as above. Its history stays as it is: a
`v2` pointer that records no stamp is the frozen `v2` of the date tag
`2026-11-26`, and a stamp whose tree still holds the version's own frozen
directory (`v2.1/`) is read from that directory.

Both read tehas-standard at `--ref` (default `refs/tags/VERSION`; a bare
line from `v3` defaults to its head tag) from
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
KIT_LINE = re.compile(rf"([0-9a-f]{{64}})  kit/({KIT_NAME})")
COUNTED = ("pattern", "standard", "mode", "comment", "start", "end")
DEFINED = ("rule", "what") + COUNTED
MENTIONS = ("AGENTS.md", "docs/architecture.md", "docs/architecture-review.md",
            "docs/architecture-rubric.md", "scripts/verify.sh", "scripts/check-generic.sh")
VERSION = re.compile(r"v[1-9][0-9]*(\.[0-9][0-9]*)?")  # a living line's first stamp is vN.0
STAMP_TAG = re.compile(r"v([1-9][0-9]*)\.([0-9][0-9]*)")  # a named stamp: the stamp, not the line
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
        self.ref = ref

    @property
    def tag(self):
        """The fetched ref's name: the date tag, or main for anything else."""
        return self.ref[len("refs/tags/"):] if self.ref.startswith("refs/tags/") else "main"

    def read(self, path):
        """The bytes of `path` at the commit, or None."""
        r = subprocess.run(["git", "show", f"{self.commit}:{path}"], cwd=self.tmp.name, capture_output=True)
        return r.stdout if r.returncode == 0 else None

    def profiles(self, version):
        out = git("ls-tree", "--name-only", f"{self.commit}:{version}/checks", cwd=self.tmp.name)
        return sorted(n[:-5] for n in out.split() if n.endswith(".toml"))


def living(version):
    """Whether a version belongs to a living line: a major from LIVING_FROM,
    or one of LIVING_SINCE. `vN` names the line, `vN.M` one of its stamps;
    the line's directory is `vN/` for both."""
    major = f"v{version[1:].split('.')[0]}"
    return int(major[1:]) >= LIVING_FROM or major in LIVING_SINCE


def first_stamp(line):
    """A living line's first stamp: `vN.0`, or the stamp it turned living at."""
    return LIVING_SINCE.get(line, f"{line}.0")


def rank(version):
    return tuple(int(n) for n in version[1:].split("."))


def line_of(version):
    """The line's directory: `v4` for `v4` and `v4.2`; the version itself
    for a frozen one (`v2.1`)."""
    return f"v{version[1:].split('.')[0]}" if living(version) else version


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


def head_stamp(source, line):
    """A living line's head as (stamp name, commit): the head tag `vN` and the
    named stamp `vN.M` that points at the same commit. Resolution reads the
    head, never a scan of the date tags: the head is the recorded answer of
    which stamp is current, made when the round last said so."""
    refs = tags_at(source)
    head = refs.get(f"refs/tags/{line}")
    if head is None:
        raise Refused(f"{line} has no head tag: the line is a draft until its first clean round "
                      f"stamps it; a line pointer follows a head (scripts/tag.py makes it)")
    stamps = []
    for ref, commit in refs.items():
        m = STAMP_TAG.fullmatch(ref[len("refs/tags/"):]) if ref.startswith("refs/tags/") else None
        if m and f"v{m[1]}" == line and commit == head:
            stamps.append((int(m[2]), ref[len("refs/tags/"):]))
    if not stamps:
        raise Refused(f"{line}: its head is not at a named stamp tag; the head only ever sits at "
                      f"a stamp, and only onto a clean one (scripts/tag.py)")
    return max(stamps)[1], head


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
    with open(os.path.join(root, path), encoding="utf-8", newline="") as f:
        return f.read()


def write(root, path, text):
    full = os.path.join(root, path)
    if os.path.islink(full):
        raise Refused(f"{path}: a symlink; a vendored file is the file itself")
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


def pointer_text(text, version, profiles, sums, stamp=None):
    """The pointer with `[standard] version` set (and `stamp`, the stamp a
    line pointer resolved to; None takes an old one out), and `[checks]`,
    `[sha256]` written last, in a fixed order."""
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
           "profiles = [" + ", ".join(f'"{p}"' for p in profiles) + "]", "", "[sha256]"]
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
    text = re.sub(r"tehas-standard v[0-9]+(\.[0-9]+)?", f"tehas-standard {version}", text, count=1)
    # the directory is a version's name, so punctuation after the link
    # (a comma, a full stop, a closing parenthesis) stays (issue 77)
    return re.sub(r"(tehas-standard/tree/)[^/\s]+/v[0-9]+(?:\.[0-9]+)?", rf"\g<1>{tag}/{directory}", text, count=1)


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


def migrate(root, version, standard, directory, stamp):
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
    vendored = {f"{LIBRARY_DIR}/{p}.toml": standard.read(f"{directory}/checks/{p}.toml") for p in used}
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
    os.makedirs(os.path.join(root, DOT), exist_ok=True)
    git("mv", POINTER, f"{DOT}/{POINTER}", cwd=root)
    git("mv", CONFIG, f"{DOT}/{CONFIG}", cwd=root)
    write(root, f"{DOT}/{CONFIG}", comment_mentions(config))
    for path, data in vendored.items():
        write(root, path, data)
    write(root, f"{DOT}/{POINTER}", pointer_text(comment_mentions(pointer), version, used,
                                                 {p: sha(d) for p, d in vendored.items()}, stamp))
    changed = [f"{DOT}/{POINTER}", f"{DOT}/{CONFIG}", *sorted(vendored)]
    for path in sorted(files):
        if path in MENTIONS or (path.startswith(".github/workflows/") and path.endswith((".yml", ".yaml"))):
            if path in vendored:
                continue
            text = read(root, path)
            new = mentions(text)
            if path == "AGENTS.md":
                new = agents(new, version, stamp or standard.tag, directory)
            if new != text:
                write(root, path, new)
                changed.append(path)
    git("add", "--", *changed, cwd=root)
    return taken, sorted(vendored)


def sync(root, version, standard, directory, stamp):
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
    new = {}
    for p in sorted(sums):
        if p.startswith(f"{ORACLE}/"):
            continue
        data = standard.read(source_of(p, directory))
        if data is None:
            raise Refused(f"{p}: the standard at {version} has no {source_of(p, directory)}")
        write(root, p, data)
        new[p] = sha(data)
    for p, data in sorted((kit or {}).items()):
        write(root, p, data)
        new[p] = sha(data)
    gone = [p for p in pinned_kit if p not in new]
    for p in gone:
        git("rm", "-q", "-f", "--ignore-unmatch", "--", p, cwd=root)
        if os.path.exists(os.path.join(root, p)):
            os.remove(os.path.join(root, p))
    write(root, path, pointer_text(text, version, profiles, new, stamp))
    changed = [path, *sorted(new)]
    if "AGENTS.md" in tracked(root):
        agents_text = read(root, "AGENTS.md")
        new_agents = agents(agents_text, version, stamp or standard.tag, directory)
        if new_agents != agents_text:
            write(root, "AGENTS.md", new_agents)
            changed.append("AGENTS.md")
    git("add", "--", *changed, cwd=root)
    return sorted(new)


def check(root, source):
    """The line pointer's drift check: the stamp the pointer records against
    the line's head, read with one `ls-remote`. A frozen stamp, and a stamp
    pointer, have nothing to follow."""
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
    if not living(version) or "." in version or (version in LIVING_SINCE and "stamp" not in standard):
        # a bare major that turned living, with no stamp recorded, is
        # that major's frozen history; `sync --version` it to follow the line
        print(f"{version}: a frozen stamp; nothing to follow.")
        return 0
    stamp, _ = head_stamp(source, version)
    if standard.get("stamp") == stamp:
        print(f"{version} at {stamp}: the line's head, in step.")
        return 0
    print(f"{version} records {standard.get('stamp') or 'no stamp'}, and the line's head is {stamp}: "
          f"run python3 -I dot_tehas.py sync --version {version} --root {root}", file=sys.stderr)
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=("migrate", "sync", "check"))
    ap.add_argument("--version", help="the standard's version or line, such as v2.1 or v4")
    ap.add_argument("--root", default=".")
    ap.add_argument("--from", dest="source", default=STANDARD_URL, help="where tehas-standard is fetched from")
    ap.add_argument("--ref", help="the commit to read (default refs/tags/VERSION; a bare line takes its head)")
    ap.add_argument("--no-run", action="store_true", help="do not run scripts/architecture.py afterwards")
    a = ap.parse_args(argv)
    try:
        if a.command == "check":
            return check(a.root, a.source)
        if not a.version:
            raise Refused("--version: needed to migrate or sync")
        if not VERSION.fullmatch(a.version):
            raise Refused(f"--version {a.version!r}: a version such as v2.1, or a line such as v4")
        directory = line_of(a.version)
        if living(a.version) and "." in a.version and rank(a.version) < rank(first_stamp(directory)):
            raise Refused(f"--version {a.version}: below {directory}'s first stamp {first_stamp(directory)}; "
                          f"what came before it is frozen history")
        stamp = None
        ref = a.ref or f"refs/tags/{a.version}"
        if living(a.version) and "." not in a.version:
            stamp, head = head_stamp(a.source, a.version)
            ref = a.ref or f"refs/tags/{stamp}"
        standard = Standard(a.source, ref)
        if stamp is None and directory != a.version and (standard.read(f"{a.version}/coding.md") is not None
                                                         or standard.read(f"{directory}/coding.md") is None):
            # a stamp of a line that turned living, read where the tree still
            # holds its frozen directory (v2.1/): history, byte for byte; a
            # tree with neither is refused naming the version's own
            directory = a.version
        if stamp is not None and standard.commit != head:
            raise Refused(f"{a.version}: --ref {ref} is not the line's head; a line pointer follows its head "
                          f"(now {stamp}), and a draft on another ref is not pinnable")
        took = f"{a.version}, resolved to {stamp}" if stamp else a.version
        if a.command == "migrate":
            taken, vendored = migrate(a.root, a.version, standard, directory, stamp)
            print(f"Moved to {DOT}/ at {took} ({standard.commit}).")
            print(f"Checks now defined by the library: {', '.join(taken) or 'none'}.")
        else:
            vendored = sync(a.root, a.version, standard, directory, stamp)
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
