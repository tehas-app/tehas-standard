#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Pack an annex release's program tarball, and check one as a vouching party does.

    annex_package.py pack  --root DIR --program FILE --program-name NAME --annex NAME
                           --tag TAG --arch ARCH --repo-id ID --commit SHA --out DIR
    annex_package.py check TARBALL --annex NAME --program-name NAME --tag TAG [--key FILE]

The plugin standard (std5/plugins.md §11a, and §3a, §4 and §11) says what
an annex package is. This tool is the same for every annex: it knows no
annex, no program and no repository.

`pack` writes `<program>-<tag>-linux-<arch>.tar.gz` in `--out`, and its
`.sha256` in the `sha256sum` format. The tarball holds the program at the
top, as `--program-name`, mode 0755, and one root `plugin/<name>/` for each
plugin folder of the repository `--root`: its `tehas-plugin.json`, its
built `dist/` and its `skills/` when the manifest names skills, and the
index `tehas-package.sha256`. Source, tests, the prototype and its oracle
stay in the repository. Folders named `node_modules`, `prototype` or
`tests` inside `dist/` are left out; a link, a dot file or anything but a
regular file or a folder in what is packed is refused. A repository with
no `plugin/` packs the program alone.

The claim is written into each packed manifest from the arguments, never
from the source tree: `requires.annex` as `{"<annex>": "<major>.<minor>"}`
of `--tag`, `repo_id` from `--repo-id` (the repository's immutable id) and
`commit` from `--commit` (40 hex). A source manifest that names any of the
three is refused. The release workflow passes them: the commit it checked
out and its code host's id for the repository.

The tarball is written the same way every time: entries sorted by path as
bytes after the program, owner and group 0, time 0, mode 0644 or 0755, one
gzip member with no name and time 0. The pack then checks its own bytes as
`check` does before it writes anything, and never overwrites a file.

`check` reads a packed tarball as a vouching party does before it vouches
(tehas: the industry's annex apply), apart from the signature: its name,
its `.sha256` beside it, the archive's rules, the program once, every other
entry a regular file or a folder under `plugin/`, each plugin root holding
what a release package holds, its index complete and holding, and each
manifest's claim of this annex at this release, with one repository id and
one commit for the whole package. It prints the vouched set the package
earns, in the vouching party's fields and order: `annex`, `tag`,
`annex_release`, `key_sha256` (with `--key`, the annex's minisign public
key file) and `plugins`.

Signatures are not this tool's. The release workflow signs the tarball and
the release's requires file with the annex's release key, each with the
trusted comment `<program> <tag> <file>`, and the vouching party checks
each before it reads the bytes: `minisign -V -p <key> -m <file>`, and the
trusted comment it prints compared with that line. signify carries no
trusted comment, so it is not enough on its own.

Exit 0 when the pack or the check holds, 1 when it is refused, naming why,
and 2 for a bad command line. Needs python3 (3.11 or later) and nothing
else.
"""
# tehas-standard std5

import argparse
import base64
import binascii
import gzip
import hashlib
import io
import json
import os
import re
import stat
import sys
import tarfile
import tempfile
import zlib

MANIFEST = "tehas-plugin.json"
INDEX = "tehas-package.sha256"
FOLDER = "plugin"
ROOT_FOLDERS = ("dist", "skills")
LEFT_OUT = {"node_modules", "prototype", "tests"}  # folders a checkout may hold in dist/; never packed
ARCHES = ("x86_64", "aarch64")
CLAIM = ("repo_id", "commit")
PROGRAM_MAX = 256 * 1024 * 1024  # the vouching party's caps (tehas: the industry's annex apply)
PLUGIN_ENTRIES_MAX = 1024
PLUGIN_BYTES_MAX = 64 * 1024 * 1024
PADDING_MAX = 1024 * 1024  # zeros after the tar's end; GNU tar pads to its record
UNPACKED_MAX = PROGRAM_MAX + PLUGIN_BYTES_MAX + 16 * 1024 * 1024  # headers and padding besides
TAG = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-(?:alpha|beta|rc)\.(?:0|[1-9][0-9]*))?")
NAME = re.compile(r"[a-z](?:[a-z0-9]|-(?=[a-z0-9]))*")  # the annex name grammar (§11)
PLUGIN_NAME = re.compile(r"[a-z][a-z0-9]{0,11}")  # tehas's manifest schema's plugin name
COMMIT = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(rb"[0-9a-f]{64}")
DIST_PATH = "dist/"
SIGNATURE_STEP = ("signatures are not checked here: check the tarball and the requires file each with "
                  "minisign -V -p <the annex's release key> -m <file>, its trusted comment "
                  "\"{program} {tag} <file>\"")


class Refused(Exception):
    pass


def annex_release(tag):
    """The annex release a tag stands for: its `<major>.<minor>`, what an
    embedded plugin claims in `requires.annex` and the vouched set's
    `annex_release`. A tag that is not vX.Y.Z, with an optional -alpha.N,
    -beta.N or -rc.N, is refused."""
    m = TAG.fullmatch(tag)
    if not m:
        raise Refused(f"{tag!r} is no release tag: vX.Y.Z, with an optional -alpha.N, -beta.N or -rc.N")
    return f"{m.group(1)}.{m.group(2)}"


def annex_name(name):
    """An annex name by the grammar of §11: 1 to 64 lower-case ASCII
    letters, digits and single hyphens, a letter first, no hyphen last,
    and never `annex`, which is reserved."""
    if not (len(name) <= 64 and NAME.fullmatch(name)) or name == "annex":
        raise Refused(f"{name!r} is no annex name: 1 to 64 lower-case letters, digits and single hyphens, "
                      f"a letter first and no hyphen last, and never annex")
    return name


def program_named(name):
    """The program's file name at the top of the tarball: the annex name
    grammar, and never `plugin`, the folder beside it."""
    if not (len(name) <= 64 and NAME.fullmatch(name)) or name == FOLDER:
        raise Refused(f"{name!r} is no program name: lower-case letters, digits and single hyphens, "
                      f"a letter first, and never {FOLDER}")
    return name


def key_sha256(text):
    """The vouched set's `key_sha256`: the sha256 of the 42 decoded bytes of
    the minisign public key's base64 line (2 algorithm, 8 key id, 32 key),
    so its comment and its line endings never change the value."""
    lines = text.splitlines()
    if len(lines) < 2:
        raise Refused("the release key: no base64 line after the comment")
    try:
        raw = base64.b64decode(lines[1].strip(), validate=True)
    except binascii.Error as e:
        raise Refused(f"the release key: its base64 line does not read: {e}") from None
    if len(raw) != 42:
        raise Refused(f"the release key: its base64 line decodes to {len(raw)} bytes, not the 42 a "
                      f"minisign public key holds")
    return hashlib.sha256(raw).hexdigest()


def tarball_name(program, tag, arch):
    return f"{program}-{tag}-linux-{arch}.tar.gz"


def sum_line(data, name):
    return f"{hashlib.sha256(data).hexdigest()}  {name}\n"


def plain(path):
    """A path within its folder: no leading slash, no empty, `.` or `..`
    part, no backslash."""
    return bool(path) and "\\" not in path and all(p not in ("", ".", "..") for p in path.split("/"))


def read_json(data, where):
    """One JSON object, each key held once at every depth: a reader that
    kept the other of a pair would read another manifest."""
    def once(pairs):
        seen = set()
        for k, _ in pairs:
            if k in seen:
                raise Refused(f"{where}: the key {k} is held twice: a reader that kept the other one would "
                              f"read another manifest, so the whole is refused")
            seen.add(k)
        return dict(pairs)
    try:
        value = json.loads(data, object_pairs_hook=once)
    except ValueError as e:
        raise Refused(f"{where} does not read as JSON: {e}") from None
    if not isinstance(value, dict):
        raise Refused(f"{where} is not a JSON object")
    return value


def skills_of(manifest, where):
    skills = manifest.get("skills", [])
    if not (isinstance(skills, list) and all(isinstance(s, str) for s in skills)):
        raise Refused(f"{where}: skills is not a list of skill folder names")
    return skills


# The check, as a vouching party reads a package.

def contents(data, name, program):
    """The program's size and the files and folders under `plugin/` of the
    tarball DATA, every archive rule checked; nothing is written."""
    unpacked = zlib.decompressobj(wbits=16 + zlib.MAX_WBITS)
    try:
        raw = unpacked.decompress(data, UNPACKED_MAX + 1)
    except zlib.error as e:
        raise Refused(f"{name} does not read as gzip: {e}") from None
    if len(raw) > UNPACKED_MAX:
        raise Refused(f"{name} unpacks to more than {UNPACKED_MAX} bytes")
    if not unpacked.eof:
        raise Refused(f"{name} does not read as gzip: it ends inside its member")
    if unpacked.unused_data:
        raise Refused(f"{name} holds more than one gzip member, or bytes after it")
    found, files, dirs, seen, entries, size = 0, {}, set(), set(), 0, 0
    try:
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as t:
            for m in t:
                shown = m.name
                try:
                    m.name.encode("utf-8")
                except UnicodeEncodeError:
                    raise Refused(f"{name}: {shown!r} is not a path in UTF-8") from None
                regular = m.type in (tarfile.REGTYPE, tarfile.AREGTYPE)
                if m.name == program:
                    found += 1
                    if found > 1:
                        raise Refused(f"{name} holds more than one {program}")
                    if not regular:
                        raise Refused(f"{name}: {shown!r} is not a regular file")
                    if m.size > PROGRAM_MAX:
                        raise Refused(f"{name}: {program} is more than the {PROGRAM_MAX} bytes a program may be")
                    continue
                if m.name == FOLDER or m.name.startswith(FOLDER + "/"):
                    entries += 1
                    if entries > PLUGIN_ENTRIES_MAX:
                        raise Refused(f"{name} holds more than {PLUGIN_ENTRIES_MAX} entries under plugin/")
                    if not (regular or m.isdir()):
                        raise Refused(f"{name}: {shown!r} is not a regular file or a folder")
                    if not plain(m.name):
                        raise Refused(f"{name}: {shown!r} is not a plain path under plugin/: an empty part, "
                                      f"a . or .. part or a backslash is refused, and only a folder may end in /")
                    if m.name in seen:
                        raise Refused(f"{name} holds {shown!r} twice")
                    seen.add(m.name)
                    if m.isdir():
                        if m.size:
                            raise Refused(f"{name}: {shown!r} is a folder that holds bytes")
                        if m.name != FOLDER:
                            dirs.add(m.name)
                        continue
                    if m.name == FOLDER:
                        raise Refused(f"{name}: {shown!r} is a file, and plugin/ is the folder of the plugins")
                    size += m.size
                    if size > PLUGIN_BYTES_MAX:
                        raise Refused(f"{name} holds more than {PLUGIN_BYTES_MAX} bytes under plugin/")
                    files[m.name] = t.extractfile(m).read()
                    continue
                if not regular:
                    raise Refused(f"{name}: {shown!r} is not a regular file")
                raise Refused(f"{name} holds {shown!r}: besides {program} it may hold only files under plugin/")
            rest = raw[t.offset:]
    except tarfile.TarError as e:
        raise Refused(f"{name} does not read as a tarball: {e}") from None
    if not found:
        raise Refused(f"{name} holds no {program}")
    if rest.strip(b"\0") or len(rest) > PADDING_MAX + tarfile.RECORDSIZE:
        raise Refused(f"{name} holds data after the end of its tar")
    return files, dirs


def folders(name, files, dirs):
    """Each plugin folder's files, by their path from its root, and the
    names of the folders at its root."""
    held = {}
    for path in [*files, *dirs]:
        rest = path[len(FOLDER) + 1:]
        if "/" not in rest and path in files:
            raise Refused(f"{name}: {path} is a file directly under plugin/, not in a plugin folder")
        folder, _, inner = rest.partition("/")
        f, tops = held.setdefault(folder, ({}, set()))
        if inner:
            if path in files:
                f[inner] = files[path]
            if "/" in inner or path in dirs:
                tops.add(inner.split("/")[0])
    for folder in held:
        if not PLUGIN_NAME.fullmatch(folder):
            raise Refused(f"{name}: plugin/{folder} is not a plugin folder: a plugin name is a lower-case "
                          f"letter and up to eleven lower-case letters or digits")
    return dict(sorted(held.items(), key=lambda kv: kv[0].encode()))


def claims(where, folder, manifest, annex, release):
    """The manifest's claim of its annex and its build."""
    named = manifest.get("name")
    if named != folder:
        raise Refused(f"{where}: name is {named!r}: the folder is {folder}, and a plugin folder is "
                      f"plugin/<name>, <name> the plugin's manifest name")
    requires = manifest.get("requires")
    annexes = requires.get("annex") if isinstance(requires, dict) else None
    if not isinstance(annexes, dict) or not annexes:
        raise Refused(f"{where}: requires.annex is needed: an embedded plugin names its annex and its "
                      f"release as the one key of this map")
    if len(annexes) != 1:
        raise Refused(f"{where}: requires.annex names {len(annexes)} annexes: one key, this package's annex")
    (key, at), = annexes.items()
    if key != annex:
        raise Refused(f"{where}: requires.annex names {key}: the package is the annex {annex}")
    if at != release:
        raise Refused(f"{where}: requires.annex names {annex} at {at!r}: the release is {release}")
    repo_id, commit = manifest.get("repo_id"), manifest.get("commit")
    if not isinstance(repo_id, str) or not repo_id:
        raise Refused(f"{where}: repo_id is needed: the immutable id of the repository the plugin was built from")
    if not isinstance(commit, str) or not COMMIT.fullmatch(commit):
        raise Refused(f"{where}: commit is needed and is 40 lower-case hex digits: the commit the plugin "
                      f"was built from")
    return repo_id, commit


def root_of(where, held, tops, names_skills):
    """A plugin root holds what a release package holds at its root (§3a)."""
    for path in held:
        top, _, rest = path.partition("/")
        if not (path in (MANIFEST, INDEX) if not rest else top in ROOT_FOLDERS):
            raise Refused(f"{where} holds {path} at its root, where a release package holds only "
                          f"{MANIFEST}, {INDEX}, dist/ and skills/")
    for top in sorted(tops):
        if top not in ROOT_FOLDERS:
            raise Refused(f"{where} holds a folder {top}/ at its root, where a release package holds only "
                          f"dist/ and skills/")
    if names_skills and "skills" not in tops:
        raise Refused(f"{where} names skill files in its manifest and holds no skills/")
    if "skills" in tops and not names_skills:
        raise Refused(f"{where} holds skills/ though its manifest names no skill files")


def index(where, held):
    """The root's index checked against its files; the package digest is
    the sha256 of the index bytes."""
    at = f"{where}/{INDEX}"
    data = held.get(INDEX)
    if data is None:
        raise Refused(f"{where} holds no {INDEX}")
    if not data.endswith(b"\n"):
        raise Refused(f"{at} does not end with a newline")
    named, previous = set(), None
    for line in data[:-1].split(b"\n"):
        if len(line) < 67 or line[64:66] != b"  " or not HEX64.fullmatch(line[:64]) or line[66:67] == b" ":
            raise Refused(f"{at} holds {line!r}: not the line sha256sum writes, 64 lower-case hex digits, "
                          f"two spaces, the path and a newline")
        try:
            path = line[66:].decode("utf-8")
        except UnicodeDecodeError:
            raise Refused(f"{at} holds {line!r}: a path not in UTF-8") from None
        if path == INDEX:
            raise Refused(f"{at} names {INDEX} itself: it names every other file of the folder")
        if not plain(path):
            raise Refused(f"{at} names {path!r}: an index path is plain, within its folder")
        if previous is not None and previous >= path.encode():
            raise Refused(f"{at} is not sorted by path as bytes, or names a path twice")
        previous = path.encode()
        if path not in held:
            raise Refused(f"{at} names {path}, which the package does not hold")
        if hashlib.sha256(held[path]).hexdigest().encode() != line[:64]:
            raise Refused(f"{where}/{path} is not the digest its index names")
        named.add(path)
    for path in sorted(held):
        if path != INDEX and path not in named:
            raise Refused(f"{where}/{path} is not in its index")
    return hashlib.sha256(data).hexdigest()


def vouch(data, name, annex, program, tag, key=None):
    """The vouched set the tarball DATA, named NAME, earns, or Refused."""
    release = annex_release(tag)
    files, dirs = contents(data, name, program)
    plugins, first = [], None
    for folder, (held, tops) in folders(name, files, dirs).items():
        where = f"{name}: plugin/{folder}"
        if MANIFEST not in held:
            raise Refused(f"{where} holds no {MANIFEST}: every folder under plugin/ is a plugin folder")
        manifest = read_json(held[MANIFEST], f"{where}/{MANIFEST}")
        names_skills = bool(skills_of(manifest, f"{where}/{MANIFEST}"))
        repo_id, commit = claims(f"{where}/{MANIFEST}", folder, manifest, annex, release)
        root_of(where, held, tops, names_skills)
        digest = index(where, held)
        if first is None:
            first = (folder, repo_id, commit)
        elif first[1] != repo_id:
            raise Refused(f"{name}: plugin/{first[0]} carries repository {first[1]} and plugin/{folder} carries "
                          f"{repo_id}: every plugin of a package is built from one annex repository")
        elif first[2] != commit:
            raise Refused(f"{name}: plugin/{first[0]} carries commit {first[2]} and plugin/{folder} carries "
                          f"{commit}: a package is built from one commit")
        plugins.append({"name": folder, "repo_id": repo_id, "commit": commit, "package_sha256": digest})
    vouched = {"annex": annex, "tag": tag, "annex_release": release}
    if key is not None:
        vouched["key_sha256"] = key
    vouched["plugins"] = plugins
    return vouched


def check(tarball, annex, program_name, tag, key=None):
    """The vouched set of the tarball at TARBALL, with its `.sha256` beside
    it, as a vouching party reads it before it vouches; the signature
    aside. KEY is the annex's minisign public key file, for `key_sha256`."""
    program_named(program_name)
    annex_name(annex)
    annex_release(tag)
    name = os.path.basename(tarball)
    if name not in (tarball_name(program_name, tag, arch) for arch in ARCHES):
        raise Refused(f"{name} is not named {tarball_name(program_name, tag, '<arch>')}, <arch> one of "
                      f"{', '.join(ARCHES)}")
    try:
        with open(tarball, "rb") as f:
            data = f.read()
    except OSError as e:
        raise Refused(f"{tarball}: {e}") from None
    try:
        with open(tarball + ".sha256", "rb") as f:
            line = f.read()
    except OSError:
        raise Refused(f"{name}.sha256: missing beside the tarball") from None
    m = re.fullmatch(rb"([0-9a-f]{64})  " + re.escape(name.encode()) + rb"\n", line)
    if not m:
        raise Refused(f"{name}.sha256 is not the line sha256sum writes for {name}: 64 lower-case hex digits, "
                      f"two spaces, the file's name and a newline, alone")
    if hashlib.sha256(data).hexdigest().encode() != m.group(1):
        raise Refused(f"{name}: its SHA-256 is not the one {name}.sha256 names")
    digest = None
    if key is not None:
        try:
            with open(key, encoding="utf-8") as f:
                digest = key_sha256(f.read())
        except (OSError, UnicodeDecodeError) as e:
            raise Refused(f"{key}: {e}") from None
    return vouch(data, name, annex, program_name, tag, digest)


# The pack.

def walk(base, top, where, leave_out=()):
    """The folders and files under BASE/TOP, by their paths from BASE,
    sorted: regular files and folders alone, no dot name, no link."""
    folders, files = [top], []
    for at, subs, names in os.walk(os.path.join(base, top)):
        rel = os.path.relpath(at, base)
        subs[:] = sorted(s for s in subs if s not in leave_out)
        for n in sorted(subs + [n for n in names if n not in leave_out]):
            path = f"{rel}/{n}"
            mode = os.lstat(os.path.join(base, path)).st_mode
            if stat.S_ISLNK(mode):
                raise Refused(f"{where}/{path} is a link, and a package holds regular files and folders alone")
            if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
                raise Refused(f"{where}/{path} is not a regular file or a folder")
            if n.startswith("."):
                raise Refused(f"{where}/{path} is a dot file or folder, which a package never carries")
            (folders if stat.S_ISDIR(mode) else files).append(path)
    return folders, files


def dist_paths(value):
    """Every string in the manifest that names a path under dist/."""
    if isinstance(value, dict):
        for v in value.values():
            yield from dist_paths(v)
    elif isinstance(value, list):
        for v in value:
            yield from dist_paths(v)
    elif isinstance(value, str) and value.startswith(DIST_PATH):
        yield value


def plugin_root(base, folder, annex, release, repo_id, commit):
    """One plugin root as the package holds it: its folders, and its files
    with their bytes, the packed manifest and the index among them."""
    where = f"plugin/{folder}"
    if not PLUGIN_NAME.fullmatch(folder):
        raise Refused(f"{where} is not a plugin folder: a plugin name is a lower-case letter and up to "
                      f"eleven lower-case letters or digits")
    at = os.path.join(base, folder)
    try:
        with open(os.path.join(at, MANIFEST), "rb") as f:
            manifest = read_json(f.read(), f"{where}/{MANIFEST}")
    except OSError as e:
        raise Refused(f"{where}/{MANIFEST}: {e.strerror}") from None
    if manifest.get("name") != folder:
        raise Refused(f"{where}/{MANIFEST}: name is {manifest.get('name')!r}: a plugin folder is plugin/<name>, "
                      f"<name> the plugin's manifest name")
    for k in CLAIM:
        if k in manifest:
            raise Refused(f"{where}/{MANIFEST} names {k}, which the release writes into the packed manifest alone")
    requires = manifest.setdefault("requires", {})
    if not isinstance(requires, dict):
        raise Refused(f"{where}/{MANIFEST}: requires is not an object")
    if "annex" in requires:
        raise Refused(f"{where}/{MANIFEST} names requires.annex, which the release writes into the packed "
                      f"manifest alone")
    skills = skills_of(manifest, f"{where}/{MANIFEST}")
    if os.path.islink(os.path.join(at, "dist")):
        raise Refused(f"{where}/dist is a link, and a package holds regular files and folders alone")
    if not os.path.isdir(os.path.join(at, "dist")):
        raise Refused(f"{where}/dist is not built: run the repository's build first")
    dirs, files = walk(at, "dist", where, LEFT_OUT)
    for path in dist_paths(manifest):
        if path not in files:
            raise Refused(f"{where}/{MANIFEST} names {path}, which is not a built file the package carries")
    has_skills = os.path.lexists(os.path.join(at, "skills"))
    if skills and not has_skills:
        raise Refused(f"{where}/{MANIFEST} names skill files and {where} holds no skills/")
    if has_skills:
        if not skills:
            raise Refused(f"{where} holds skills/ though its manifest names no skill files")
        if os.path.islink(os.path.join(at, "skills")) or not os.path.isdir(os.path.join(at, "skills")):
            raise Refused(f"{where}/skills is not a folder")
        for s in sorted(os.listdir(os.path.join(at, "skills"))):
            if s not in skills:
                raise Refused(f"{where}/skills/{s} is a skill folder the manifest does not name")
        for s in skills:
            if not os.path.isdir(os.path.join(at, "skills", s)):
                raise Refused(f"{where}/{MANIFEST} names the skill {s}, and {where}/skills/{s} is not there")
        more_dirs, more_files = walk(at, "skills", where)
        dirs, files = dirs + more_dirs, files + more_files
    requires["annex"] = {annex: release}
    manifest["repo_id"], manifest["commit"] = repo_id, commit
    held = {MANIFEST: ((json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode(), False)}
    for path in files:
        with open(os.path.join(at, path), "rb") as f:
            held[path] = (f.read(), os.stat(os.path.join(at, path)).st_mode & 0o111 != 0)
    held[INDEX] = ("".join(sum_line(held[p][0], p) for p in sorted(held, key=str.encode)).encode(), False)
    return dirs, held


def entry(name, data=None, executable=False):
    info = tarfile.TarInfo(name)
    info.mtime, info.uid, info.gid, info.uname, info.gname = 0, 0, 0, "", ""
    if data is None:
        info.type, info.mode = tarfile.DIRTYPE, 0o755
    else:
        info.size, info.mode = len(data), 0o755 if executable else 0o644
    return info


def pack(root, program, program_name, annex, tag, arch, repo_id, commit, out):
    """Pack the annex repository ROOT's release for ARCH into OUT, and
    return the tarball's path. Everything is read and checked before
    anything is written."""
    program_named(program_name)
    annex_name(annex)
    release = annex_release(tag)
    if arch not in ARCHES:
        raise Refused(f"{arch!r} is no architecture: one of {', '.join(ARCHES)}")
    if not (0 < len(repo_id) <= 64) or any(ord(c) < 32 or ord(c) == 127 for c in repo_id):
        raise Refused("repo_id is not one line of 1 to 64 characters: the repository's immutable id")
    if not COMMIT.fullmatch(commit):
        raise Refused(f"commit {commit!r} is not 40 lower-case hex digits: the commit the release is built from")
    if not os.path.lexists(program):
        raise Refused(f"no program at {program}")
    if not stat.S_ISREG(os.lstat(program).st_mode):
        raise Refused(f"{program} is not a regular file")
    name = tarball_name(program_name, tag, arch)
    target = os.path.join(out, name)
    for at in (target, target + ".sha256"):
        if os.path.lexists(at):
            raise Refused(f"{at} is there already, and a pack never overwrites")
    with open(program, "rb") as f:
        program_bytes = f.read()
    base = os.path.join(root, FOLDER)
    roots = []
    if os.path.lexists(base):
        if os.path.islink(base) or not os.path.isdir(base):
            raise Refused(f"{FOLDER} is not a folder")
        for folder in sorted(os.listdir(base), key=str.encode):
            if not os.path.isdir(os.path.join(base, folder)) or os.path.islink(os.path.join(base, folder)):
                raise Refused(f"{FOLDER}/{folder} is directly under plugin/, where only plugin folders sit")
            roots.append((folder, *plugin_root(base, folder, annex, release, repo_id, commit)))
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as t:
        t.addfile(entry(program_name, program_bytes, True), io.BytesIO(program_bytes))
        listed = []
        if roots:
            listed.append((FOLDER, None, False))
        for folder, dirs, held in roots:
            listed.append((f"{FOLDER}/{folder}", None, False))
            listed += [(f"{FOLDER}/{folder}/{d}", None, False) for d in dirs]
            listed += [(f"{FOLDER}/{folder}/{p}", data, x) for p, (data, x) in held.items()]
        for path, data, x in sorted(listed, key=lambda e: e[0].encode()):
            t.addfile(entry(path, data, x), None if data is None else io.BytesIO(data))
    packed = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=packed, mtime=0, compresslevel=9) as z:
        z.write(raw.getvalue())
    data = packed.getvalue()
    vouch(data, name, annex, program_name, tag)
    os.makedirs(out, exist_ok=True)
    for at, body in ((target, data), (target + ".sha256", sum_line(data, name).encode())):
        fd, tmp = tempfile.mkstemp(dir=out, prefix=".pack-")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(body)
            os.chmod(tmp, 0o644)
            os.rename(tmp, at)
        except BaseException:
            os.unlink(tmp)
            raise
    return target


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pack", help="pack one architecture's program tarball")
    p.add_argument("--root", default=".", help="the annex repository, which holds plugin/")
    p.add_argument("--program", required=True, help="the built program for ARCH")
    p.add_argument("--out", required=True, help="the folder the tarball and its .sha256 go to")
    for a in ("--repo-id", "--commit", "--arch"):
        p.add_argument(a, required=True)
    c = sub.add_parser("check", help="check a packed tarball as a vouching party does, the signature aside")
    c.add_argument("tarball")
    c.add_argument("--key", help="the annex's minisign public key file, for key_sha256")
    for s in (p, c):
        s.add_argument("--annex", required=True, help="the annex's name")
        s.add_argument("--program-name", required=True, help="the program's name at the top of the tarball")
        s.add_argument("--tag", required=True, help="the release tag, vX.Y.Z with an optional prerelease")
    a = ap.parse_args(argv)
    try:
        if a.command == "pack":
            print(pack(a.root, a.program, a.program_name, a.annex, a.tag, a.arch, a.repo_id, a.commit, a.out))
        else:
            vouched = check(a.tarball, a.annex, a.program_name, a.tag, a.key)
            print(json.dumps(vouched, indent=2))
            print("annex_package: " + SIGNATURE_STEP.format(program=a.program_name, tag=a.tag), file=sys.stderr)
    except Refused as e:
        print(f"annex_package: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
