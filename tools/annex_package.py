#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Pack an annex release's program tarball, and check one as a vouching party does.

    annex_package.py pack  --root DIR --program FILE --repository NAME --program-name NAME
                           [--with-program NAME=FILE]... --annex NAME --tag TAG --arch ARCH --repo-id ID --commit SHA --out DIR
    annex_package.py check TARBALL --annex NAME --repository NAME --program-name NAME --tag TAG [--key FILE]

The plugin standard (std5/plugins.md §11a, and §3a, §4 and §11) says what
an annex package is. This tool is the same for every annex: it knows no
annex, no program and no repository.

`pack` writes `<repository>-<tag>-linux-<arch>.tar.gz` in `--out`, and its
`.sha256` in the `sha256sum` format. The tarball is one top folder
`<repository>-<tag>/`, holding `VERSION` (the tag on its one line), `COMMIT`
(the commit the release is built from) and `LICENSE` (the repository's own,
read from its root) at its top, the program in `bin/` as `--program-name`,
mode 0755, each `--with-program` beside it, and one root `plugin/<name>/` for each plugin folder of the
repository `--root`: its `tehas-plugin.json`, its built `dist/` whole and
its `skills/` when the manifest names skills, and the index
`tehas-package.sha256`; nothing else. A package with more than one program
also holds `PROGRAMS` at its top: the line `sha256sum` writes for each file
under `bin/`, sorted by path as bytes. A package with one has no such file
and is, byte for byte, what it was before a second could be packed. Source, tests, the prototype and its
oracle stay in the repository, outside `dist/`. A link, a dot file, a name
not in UTF-8 or anything but a regular file or a folder in what is packed,
the manifest, the program and the licence included, is refused, and so is a
program that is an ELF file for another machine than `--arch`. Under the
repository pack reads one way only: `plugin/`, each plugin folder, its
manifest, and every folder and file under `dist/` and `skills/` is opened
from its parent's descriptor, one part of the path at a time, without
following a link, a file without blocking, and each is checked on its own
descriptor: a folder must be a folder and a file a regular file. So no link
anywhere on a path is followed, whenever it appears, and a FIFO is never
waited on. The program, outside the repository, is opened from its path
without following a link in its last part and without blocking, and its size
is checked against the cap before it is read; the other files are read whole
and capped in the check of the packed bytes. The manifest names each skill
by its folder, `skills/<name>`, or by a file in it, `skills/<name>/<file>`;
each named folder must hold `SKILL.md`, and each folder under `skills/` must
be named. A repository with no `plugin/` packs the program alone, under the
same top folder; its root must hold a `LICENSE` either way.

The claim is written into each packed manifest from the arguments, never
from the source tree: `requires.annex` as `{"<annex>": "<major>.<minor>"}`
of `--tag`, `repo_id` from `--repo-id` (the repository's immutable id) and
`commit` from `--commit` (40 hex). A source manifest that names any of the
three is refused. The release workflow passes them: the commit it checked
out and its code host's id for the repository.

The tarball is written the same way every time: the top folder and the
program are written first, the rest as entries sorted by path as bytes,
owner and group 0, time 0, mode 0644 or 0755, one gzip member with no
name and time 0. The pack then checks its own bytes as
`check` does before it writes anything, and never overwrites a file.

`check` reads a packed tarball as a vouching party does before it vouches
(tehas: the industry's annex apply), apart from the signature, and is
stricter in one thing: it reads which machine an ELF program is for. It reads
the tar headers itself, 512 bytes at a time, as that reader does, and
refuses every form it cannot read the same way: anything `check` takes,
the vouching party takes, a package with several programs only one that
takes several. It checks the file's name,
its `.sha256` beside it, the archive's rules, the one top folder
`<repository>-<tag>/` holding `VERSION`, `COMMIT` and `LICENSE` at its top
and the program once under `bin/`, further programs only when `PROGRAMS`
lists them all, each then of mode 0755 in the archive, all for the
architecture the file is named for where they are ELF files, every other entry a regular file or a
folder under `plugin/`, each plugin root holding
what a release package holds, its index complete and holding, and each
manifest's claim of this annex at this release, with one repository id and
one commit for the whole package. It prints the vouched set the package
earns, in the vouching party's fields and order: `annex`, `tag`,
`annex_release`, `key_sha256` (with `--key`, the annex's minisign public
key file) and `plugins`.

Signatures are not this tool's. The release workflow, or the
annex's owner at home, signs the tarball and
the release's requires file with the annex's release key, each with the
trusted comment `<repository> <tag> <file>`, prehashed (minisign's default;
a legacy signature, `minisign -S -l`, is refused), and the vouching party
checks each before it reads the bytes: `minisign -V -H -p <key> -m <file>`,
and the trusted comment it prints compared with that line. signify carries
no trusted comment, so it is not enough on its own.

Exit 0 when the pack or the check holds, 1 when it is refused, naming why,
and 2 for a bad command line, an option given twice included
(`--with-program` is given once for each further program). Needs
python3 (3.11 or later) and nothing else.
"""
# tehas-standard std5

import argparse
import base64
import binascii
import errno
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
BIN = "bin"
TOP_FILES = ("VERSION", "COMMIT", "LICENSE")
PROGRAMS = "PROGRAMS"  # at the top beside them, when there is more than one program
ROOT_FOLDERS = ("dist", "skills")
ARCHES = ("x86_64", "aarch64")
MACHINES = {62: "x86_64", 183: "aarch64"}  # e_machine of the ELF header
CLAIM = ("repo_id", "commit")
PROGRAM_MAX = 256 * 1024 * 1024  # all programs together; the vouching party's caps (tehas: the industry's annex apply)
PROGRAMS_MAX = 8
PLUGIN_ENTRIES_MAX = 1024
PLUGIN_BYTES_MAX = 64 * 1024 * 1024
PADDING_MAX = 1024 * 1024  # zeros after the tar's end; GNU tar pads to its record
UNPACKED_MAX = PROGRAM_MAX + PLUGIN_BYTES_MAX + 16 * 1024 * 1024  # headers and padding besides
COMPRESSED_MAX = UNPACKED_MAX + 1024 * 1024  # what is read of the tarball, before it is unpacked
KEY_MAX = 4096  # a minisign public key file is two short lines
BLOCK = 512
# The pax keys a header may carry. Everything else is refused, GNU.sparse.*
# and linkpath among them: the vouching party's reader ignores them, so a
# reader that honoured one would read another archive.
PAX_KEYS = {"path", "size", "mtime", "atime", "ctime", "uid", "gid", "uname", "gname"}
REGULAR, FOLDER_TYPE, PAX, LONG_NAME = (b"0", b"\x00"), b"5", b"x", b"L"
REFUSED_TYPES = {b"g": "a pax global header", b"S": "a GNU sparse file", b"K": "a GNU long link name"}
USTAR_MAGIC, GNU_MAGIC = b"ustar\x0000", b"ustar  \x00"
# A skill by its folder, skills/<name> (§3c, §4), or by a file in it,
# skills/<name>/<file>: both are paths the host schema's pattern takes.
SKILL_PART = re.compile(r"[A-Za-z0-9._-]+")
SKILL_FILE = "SKILL.md"
DIGITS_MAX = 20  # u64 has 20 decimal digits; no number read is longer
U64_MAX = 2 ** 64 - 1
# What Rust's str::trim takes away, Unicode White_Space; Python's strip()
# also takes \x1c to \x1f, which it keeps.
WHITE_SPACE = "\t\n\x0b\x0c\r \x85\xa0\u1680" + "".join(map(chr, range(0x2000, 0x200B))) + \
    "\u2028\u2029\u202f\u205f\u3000"
TAG = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-(?:alpha|beta|rc)\.(?:0|[1-9][0-9]*))?")
NAME = re.compile(r"[a-z](?:[a-z0-9]|-(?=[a-z0-9]))*")  # the annex name grammar (§11)
PLUGIN_NAME = re.compile(r"[a-z][a-z0-9]{0,11}")  # tehas's manifest schema's plugin name
COMMIT = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(rb"[0-9a-f]{64}")
PROGRAMS_LINE = re.compile(rb"([0-9a-f]{64})  bin/([a-z0-9-]+)")
NAMED_PATHS = ("dist/",)
SIGNATURE_STEP = ("signatures are not checked here: check the tarball and the requires file each with "
                  "minisign -V -H -p <the annex's release key> -m <file>, prehashed, its trusted comment "
                  "\"{repository} {tag} <file>\"")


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
    """The program's name under `bin/` of the top folder: the annex name
    grammar, and never `plugin`, the folder beside it."""
    if not (len(name) <= 64 and NAME.fullmatch(name)) or name == FOLDER:
        raise Refused(f"{name!r} is no program name: lower-case letters, digits and single hyphens, "
                      f"a letter first, and never {FOLDER}")
    return name


def programs_list(programs):
    """PROGRAMS for the programs {name: bytes}: one line for each file under
    bin/, sorted by path as bytes."""
    return "".join(sum_line(programs[n], f"{BIN}/{n}") for n in sorted(programs, key=str.encode)).encode()


def programs_held(listed, programs, program, name):
    """The PROGRAMS file LISTED, None when there is none, fits the PROGRAMS
    {name: bytes} the tarball NAME holds: there exactly when there is more
    than one, each named once, and every digest holds."""
    if listed is None:
        if len(programs) > 1:
            other = next(n for n in sorted(programs) if n != program)
            raise Refused(f"{name} holds {BIN}/{other}: {BIN}/ holds the program {program} alone when there is "
                          f"no {PROGRAMS} at the top that lists them all")
        return
    if len(programs) < 2:
        raise Refused(f"{name} holds {PROGRAMS} and one program: the list is there only when there are more")
    if not listed.endswith(b"\n"):
        raise Refused(f"{name}: {PROGRAMS} does not end with a newline")
    named, previous = set(), b""
    for line in listed[:-1].split(b"\n"):
        m = PROGRAMS_LINE.fullmatch(line)
        if not m:
            raise Refused(f"{name}: {PROGRAMS} holds {line!r}: not the line sha256sum writes, 64 lower-case hex "
                          f"digits, two spaces and {BIN}/<program>")
        if previous >= m.group(2):
            raise Refused(f"{name}: {PROGRAMS} is not sorted by path as bytes, or names a program twice")
        previous = m.group(2)
        one = previous.decode("ascii")
        if one not in programs:
            raise Refused(f"{name}: {PROGRAMS} names {BIN}/{one}, which is not there")
        if hashlib.sha256(programs[one]).hexdigest().encode() != m.group(1):
            raise Refused(f"{name}: {BIN}/{one} is not the one whose digest {PROGRAMS} names")
        named.add(one)
    for one in sorted(programs):
        if one not in named:
            raise Refused(f"{name}: {PROGRAMS} does not name {BIN}/{one}")


def repository_named(name):
    """The repository's own name: it names the release's file, its one top
    folder and the first word of each signature's trusted comment."""
    if not (len(name) <= 64 and NAME.fullmatch(name)):
        raise Refused(f"{name!r} is no repository name: 1 to 64 lower-case letters, digits and single "
                      f"hyphens, a letter first and no hyphen last")
    return name


def key_sha256(text):
    """The vouched set's `key_sha256`: the sha256 of the 42 decoded bytes of
    the minisign public key's base64 line (2 algorithm, 8 key id, 32 key),
    so its comment and its line endings never change the value."""
    # Split as the vouching party splits it: at \n alone, a \r before it
    # dropped, and no empty line after a last \n.
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]
    if len(lines) < 2:
        raise Refused("the release key: no base64 line after the comment")
    try:
        raw = base64.b64decode(lines[1].strip(WHITE_SPACE), validate=True)
    except (binascii.Error, ValueError) as e:
        raise Refused(f"the release key: its base64 line does not read: {e}") from None
    if len(raw) != 42:
        raise Refused(f"the release key: its base64 line decodes to {len(raw)} bytes, not the 42 a "
                      f"minisign public key holds")
    return hashlib.sha256(raw).hexdigest()


def tarball_name(repository, tag, arch):
    return f"{repository}-{tag}-linux-{arch}.tar.gz"


def for_arch(data, shown, arch):
    """Refuse the program DATA when it is an ELF file that is not for ARCH,
    the architecture its tarball is named for. Of a program that is no
    ELF file, such as a script, the machine is not read."""
    if not data.startswith(b"\x7fELF"):
        return
    if len(data) < 20:
        raise Refused(f"{shown} ends inside its ELF header, and its tarball is named for {arch}")
    bits, order = data[4], data[5]
    machine = int.from_bytes(data[18:20], "big" if order == 2 else "little")
    it_is = MACHINES.get(machine, f"machine {machine}")
    if bits != 2:
        it_is += ", 32-bit"
    if order != 1:
        it_is += ", big-endian"
    if it_is != arch:
        raise Refused(f"{shown} is for {it_is}, and its tarball is named for {arch}")


def sum_line(data, name):
    return f"{hashlib.sha256(data).hexdigest()}  {name}\n"


def plain(path):
    """A path within its folder: no leading slash, no empty, `.` or `..`
    part, no backslash."""
    return bool(path) and "\\" not in path and all(p not in ("", ".", "..") for p in path.split("/"))


def finite_float(text, where):
    """A JSON number as a float, refused when it is too large for one: pack
    writes the manifest again and could not write it back."""
    value = float(text)
    if value in (float("inf"), float("-inf")):
        raise Refused(f"{where} holds {text[:40]}, a number too large for this tool to write back")
    return value


def read_json(data, where, finite=False):
    """One JSON object as the vouching party's reader takes it: UTF-8 with
    no byte order mark, no NaN or Infinity, no lone surrogate, each key held
    once at every depth: a reader that kept the other of a pair would read
    another manifest."""
    if data.startswith(b"\xef\xbb\xbf"):
        raise Refused(f"{where} begins with a byte order mark: a manifest is UTF-8 with none")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Refused(f"{where} is not UTF-8: {e}") from None

    def constant(c):
        raise Refused(f"{where} holds {c}, which JSON does not have")

    def surrogates(v):
        if isinstance(v, str):
            if any(0xD800 <= ord(c) <= 0xDFFF for c in v):
                raise Refused(f"{where} holds a lone surrogate, which a JSON reader refuses")
        elif isinstance(v, dict):
            for k, x in v.items():
                surrogates(k)
                surrogates(x)
        elif isinstance(v, list):
            for x in v:
                surrogates(x)

    def once(pairs):
        seen = set()
        for k, _ in pairs:
            if k in seen:
                raise Refused(f"{where}: the key {k} is held twice: a reader that kept the other one would "
                              f"read another manifest, so the whole is refused")
            seen.add(k)
        return dict(pairs)
    try:
        value = json.loads(text, object_pairs_hook=once, parse_constant=constant,
                           parse_float=lambda t: finite_float(t, where) if finite else float(t))
        surrogates(value)
    except ValueError as e:
        raise Refused(f"{where} does not read as JSON: {e}") from None
    except RecursionError:
        raise Refused(f"{where} nests deeper than this reader follows") from None
    if not isinstance(value, dict):
        raise Refused(f"{where} is not a JSON object")
    return value


def skills_of(manifest, where):
    """The skills the manifest names; `null` names none, as the vouching
    party reads it. Each is a skill's folder, `skills/<name>`, or a file in
    it, `skills/<name>/<file>`, with no empty, `.` or `..` part."""
    skills = manifest.get("skills")
    if skills is None:
        return []
    if not (isinstance(skills, list) and all(isinstance(s, str) for s in skills)):
        raise Refused(f"{where}: skills is not a list of skill paths")
    for s in skills:
        parts = s.split("/")
        if not (parts[0] == "skills" and len(parts) in (2, 3) and plain(s)
                and all(SKILL_PART.fullmatch(x) for x in parts[1:])):
            raise Refused(f"{where}: skills names {s!r}, which is not a skill: its folder skills/<name>, or "
                          f"a file in it, skills/<name>/<file>, of letters, digits, '.', '_' and '-', with no "
                          f"empty, '.' or '..' part")
    seen = set()
    for s in skills:
        name = s.split("/")[1]
        if name in seen:
            raise Refused(f"{where}: skills names the skill {name} twice; skill names are unique in a package")
        seen.add(name)
    return skills


def skills_named(skills, where, paths):
    """Each folder under skills/ among PATHS, the root's files and folders
    by their path from the root, is a skill the manifest names (§3c)."""
    named = {s.split("/")[1] for s in skills}
    for path in sorted(paths):
        parts = path.split("/")
        if parts[0] != "skills" or len(parts) < 2:
            continue
        if len(parts) == 2 and path in paths and paths[path]:
            raise Refused(f"{where}/{path} is a file directly under skills/, not in a skill's folder")
        if parts[1] not in named:
            raise Refused(f"{where}/skills/{parts[1]} is a skill folder the manifest does not name")


def skills_held(skills, where, holds):
    """Each named skill's folder holds SKILL.md, and a named file is there:
    HOLDS answers whether the root holds a file at a path."""
    for s in skills:
        folder = "/".join(s.split("/")[:2])
        if not holds(f"{folder}/{SKILL_FILE}"):
            raise Refused(f"{where} names the skill {s}, and {folder}/{SKILL_FILE} is not in the package")
        if s.count("/") == 2 and not holds(s):
            raise Refused(f"{where} names {s}, which is not a file the package carries")


# The check, as a vouching party reads a package.

def octal(field, what, at, name):
    """A numeric header field as octal digits, padded with spaces or NULs.
    A base-256 field is refused: the pack never writes one."""
    digits = field.split(b"\x00", 1)[0].strip(b" ")
    if not digits or len(digits) > 22 or not all(0x30 <= b <= 0x37 for b in digits):
        raise Refused(f"{name} does not read as a tarball: the {what} field of the header at byte {at} "
                      f"is not octal digits")
    return int(digits, 8)


def number(digits):
    """Decimal digits as an int, at most DIGITS_MAX of them and within u64,
    or None: no number read here is longer."""
    if not (0 < len(digits) <= DIGITS_MAX and digits.isdigit() and digits.isascii()):
        return None
    n = int(digits)
    return n if n <= U64_MAX else None


def pax_records(data, at, name):
    """The records of a pax header, read so that the vouching party's
    reader reads the same ones: it splits the data at every newline and
    takes a line only when its length, counting the newline, is the one
    the line gives. So the data ends with a newline, every line is one
    record, no value holds a newline, and no line is empty. Each key is
    of PAX_KEYS and held once."""
    bad = (f"{name}: the pax header at byte {at} does not hold a pax record at line {{}}: each record is one "
           f"line, its length counting its newline, with no newline inside a value and no empty line")
    if not data.endswith(b"\n"):
        raise Refused(bad.format(1))
    records = {}
    for n, line in enumerate(data[:-1].split(b"\n"), 1):
        space = line.find(b" ")
        length = number(line[:space]) if space > 0 and not line.startswith(b"0") else None
        key, eq, value = line[space + 1:].partition(b"=")
        if length != len(line) + 1 or not eq:
            raise Refused(bad.format(n))
        try:
            key = key.decode("utf-8")
        except UnicodeDecodeError:
            raise Refused(bad.format(n)) from None
        if key not in PAX_KEYS:
            raise Refused(f"{name}: the pax header at byte {at} holds the key {key!r}, which a package never "
                          f"carries: only {', '.join(sorted(PAX_KEYS))}")
        if key in records:
            raise Refused(f"{name}: the pax header at byte {at} holds {key} twice")
        records[key] = value
    if "size" in records and number(records["size"]) is None:
        raise Refused(f"{name}: the pax header at byte {at} gives a size that is not a number of at most "
                      f"{DIGITS_MAX} digits within u64")
    return records


def entries(raw, name):
    """The members of the tar RAW, each (path bytes, type, data as stored,
    the header's mode field, the byte its header is at),
    read header by header as the vouching party's reader reads them: a
    GNU long name or else a pax path over the header's path, a ustar prefix
    joined, a pax size over the header's. What that reader would read
    otherwise, or not at all, is refused. Ends at the first zero block."""
    zero = bytes(BLOCK)
    at, long_name, records = 0, None, None
    while True:
        if at == len(raw):
            raise Refused(f"{name} does not read as a tarball: no end of archive, the zero block")
        if at + BLOCK > len(raw):
            raise Refused(f"{name} does not read as a tarball: it ends inside the header at byte {at}")
        h = raw[at:at + BLOCK]
        if h == zero:
            if long_name is not None or records is not None:
                raise Refused(f"{name}: an extension header before byte {at} describes no member")
            rest = raw[at + BLOCK:]
            if rest.strip(b"\x00"):
                raise Refused(f"{name} holds data after the end of its tar")
            if len(rest) > PADDING_MAX:
                raise Refused(f"{name} holds more than {PADDING_MAX} bytes of padding after the end of its tar")
            return
        if sum(h[:148]) + sum(h[156:]) + 8 * 32 != octal(h[148:156], "checksum", at, name):
            raise Refused(f"{name} does not read as a tarball: the header at byte {at} has a bad checksum "
                          f"(the unsigned sum)")
        magic = h[257:265]
        if magic not in (USTAR_MAGIC, GNU_MAGIC):
            raise Refused(f"{name} does not read as a tarball: the header at byte {at} is neither ustar nor GNU")
        if magic == GNU_MAGIC and h[345:500].strip(b"\x00"):
            raise Refused(f"{name}: the GNU header at byte {at} holds bytes in the ustar prefix field, which "
                          f"readers take apart")
        kind = h[156:157]
        if kind in REFUSED_TYPES:
            raise Refused(f"{name}: the header at byte {at} is an entry of type {kind.decode()}, "
                          f"{REFUSED_TYPES[kind]}, which a package never holds")
        size = octal(h[124:136], "size", at, name)
        if records is not None and "size" in records and kind not in (PAX, LONG_NAME):
            size = number(records["size"])
        start = at + BLOCK
        data = raw[start:start + size]
        if len(data) != size:
            raise Refused(f"{name} does not read as a tarball: it ends inside the member at byte {at}")
        at = start + size + (-size % BLOCK)
        if kind == PAX:
            if records is not None:
                raise Refused(f"{name}: two pax headers describe one member, at byte {start - BLOCK}")
            records = pax_records(data, start - BLOCK, name)
            continue
        if kind == LONG_NAME:
            if long_name is not None:
                raise Refused(f"{name}: two long names describe one member, at byte {start - BLOCK}")
            long_name = data[:-1] if data.endswith(b"\x00") else data
            continue
        if long_name is not None and records is not None and "path" in records:
            raise Refused(f"{name}: the member at byte {start - BLOCK} has two names, a GNU long name and a "
                          f"pax path, which readers take apart")
        if long_name is not None:
            path = long_name
        elif records is not None and "path" in records:
            path = records["path"]
        else:
            field = h[0:100]
            prefix = h[345:500]
            path = field.split(b"\x00", 1)[0]
            if magic == USTAR_MAGIC and (prefix[0] != 0 or b"\\" in field):
                joined = prefix.split(b"\x00", 1)[0]
                path = (joined + b"/" if joined else b"") + path
        long_name = records = None
        yield path, kind, data, h[100:108], start - BLOCK


def contents(data, name, repository, tag, program):
    """The files and folders under the top folder of the tarball DATA,
    every archive rule checked; nothing is written. The program is for
    the architecture NAME ends in. The package is one
    top folder `<repository>-<tag>/` holding VERSION, COMMIT and LICENSE
    at its top, the program under bin/, with further ones only when
    PROGRAMS lists them all, and every other entry under
    `plugin/`; the files and folders are given back by their path below
    the top folder."""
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
    arch = next(a for a in ARCHES if name == tarball_name(repository, tag, a))
    top = f"{repository}-{tag}/"
    files, dirs, seen, tops, programs, modes = {}, set(), set(), {}, {}, {}
    count, size = 0, 0
    for path, kind, body, mode, at in entries(raw, name):
        shown = path.decode("utf-8", "replace")
        regular = kind in REGULAR
        folder = kind == FOLDER_TYPE
        if not (regular or folder):
            raise Refused(f"{name}: {shown!r} is an entry of type {kind.decode()}, not a regular file or a folder")
        if not path.startswith(top.encode()):
            raise Refused(f"{name} holds {shown!r}: the package is one top folder {top[:-1]}, and this "
                          f"entry is not under it")
        try:
            rest = path.decode("utf-8")[len(top):]
        except UnicodeDecodeError:
            raise Refused(f"{name}: {shown!r} is not a path in UTF-8") from None
        if rest == "":
            if not folder:
                raise Refused(f"{name}: {shown!r} is not a plain path under {top[:-1]}: only a folder may "
                              f"end in /")
            if body:
                raise Refused(f"{name}: {shown!r} is a folder that holds bytes")
            if rest in seen:
                raise Refused(f"{name} holds {shown!r} twice")
            seen.add(rest)
            continue
        if rest.endswith("/") and not folder:
            raise Refused(f"{name}: {shown!r} is not a plain path under {top[:-1]}: only a folder may "
                          f"end in /")
        rest_name = rest[:-1] if rest.endswith("/") else rest
        if rest_name == BIN and folder:
            if body:
                raise Refused(f"{name}: {shown!r} is a folder that holds bytes")
            if rest in seen:
                raise Refused(f"{name} holds {shown!r} twice")
            seen.add(rest)
            continue
        if rest_name == BIN or rest_name.startswith(BIN + "/"):
            if not regular:
                raise Refused(f"{name}: {shown!r} is an entry of type {kind.decode()}, not a regular file")
            try:
                one = program_named(rest_name[len(BIN) + 1:])
            except Refused as e:
                raise Refused(f"{name}: under {BIN}/, {e}") from None
            if one in programs:
                raise Refused(f"{name} holds more than one {one}")
            if len(programs) == PROGRAMS_MAX:
                raise Refused(f"{name} holds more than {PROGRAMS_MAX} programs")
            programs[one], modes[one] = body, (mode, at)
            if sum(map(len, programs.values())) > PROGRAM_MAX:
                raise Refused(f"{name}: with {one} it holds more than the {PROGRAM_MAX} bytes a program may be, "
                              f"or all of them together")
            for_arch(body, f"{name}: {one}", arch)
            continue
        if rest_name in (*TOP_FILES, PROGRAMS):
            if not regular:
                raise Refused(f"{name}: {shown!r} is an entry of type {kind.decode()}, not a regular file")
            if rest_name in tops:
                raise Refused(f"{name} holds {shown!r} twice")
            tops[rest_name] = body
            if rest == "VERSION" and body != (tag + "\n").encode():
                raise Refused(f"{name}: VERSION is not the release's tag {tag}")
            if rest == "COMMIT" and not (len(body) == 41 and body.endswith(b"\n")
                                         and COMMIT.fullmatch(body[:40].decode("ascii", "replace"))):
                raise Refused(f"{name}: COMMIT is not the commit the release is built from: 40 lower-case "
                              f"hex digits and a newline")
            continue
        if not rest.startswith(FOLDER + "/"):
            raise Refused(f"{name} holds {shown!r}: under the top folder it may hold {program} in {BIN}/, "
                          f"{', '.join((*TOP_FILES, PROGRAMS))} at its top, and nothing but entries under {FOLDER}/")
        count += 1
        if count > PLUGIN_ENTRIES_MAX:
            raise Refused(f"{name} holds more than {PLUGIN_ENTRIES_MAX} entries under plugin/")
        stripped = rest[:-1] if rest.endswith("/") else rest
        if not plain(stripped) or (rest.endswith("/") and not folder):
            raise Refused(f"{name}: {shown!r} is not a plain path under plugin/: an empty part, a . or .. "
                          f"part or a backslash is refused, and only a folder may end in /")
        if stripped in seen:
            raise Refused(f"{name} holds {shown!r} twice")
        seen.add(stripped)
        if folder:
            if body:
                raise Refused(f"{name}: {shown!r} is a folder that holds bytes")
            if stripped != FOLDER:
                dirs.add(stripped)
            continue
        size += len(body)
        if size > PLUGIN_BYTES_MAX:
            raise Refused(f"{name} holds more than {PLUGIN_BYTES_MAX} bytes under plugin/")
        files[stripped] = body
    if program not in programs:
        raise Refused(f"{name} holds no {BIN}/{program}")
    programs_held(tops.get(PROGRAMS), programs, program, name)
    for one in sorted(modes) if len(programs) > 1 else ():
        held = octal(modes[one][0], "mode", modes[one][1], name)
        if held != 0o755:
            raise Refused(f"{name}: {BIN}/{one} has mode {held:04o}, not 0755")
    for top_file in TOP_FILES:
        if top_file not in tops:
            raise Refused(f"{name} holds no {top_file} at the top of its top folder")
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
        raise Refused(f"{where} names a skill's folder in its manifest and holds no skills/")
    if "skills" in tops and not names_skills:
        raise Refused(f"{where} holds skills/ though its manifest names no skill's folder")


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


def vouch(data, name, annex, repository, program, tag, key=None):
    """The vouched set the tarball DATA, named NAME, earns, or Refused."""
    release = annex_release(tag)
    files, dirs = contents(data, name, repository, tag, program)
    plugins, first = [], None
    for folder, (held, tops) in folders(name, files, dirs).items():
        where = f"{name}: plugin/{folder}"
        if MANIFEST not in held:
            raise Refused(f"{where} holds no {MANIFEST}: every folder under plugin/ is a plugin folder")
        manifest = read_json(held[MANIFEST], f"{where}/{MANIFEST}")
        skills = skills_of(manifest, f"{where}/{MANIFEST}")
        repo_id, commit = claims(f"{where}/{MANIFEST}", folder, manifest, annex, release)
        root_of(where, held, tops, bool(skills))
        skills_held(skills, f"{where}/{MANIFEST}", lambda path: path in held)
        base = f"{FOLDER}/{folder}/"
        paths = {p: True for p in held}
        paths.update({d[len(base):]: False for d in dirs if d.startswith(base)})
        skills_named(skills, where, paths)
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


def read_regular(path, shown, cap=None, follow=True):
    """The bytes of PATH: see read_with_mode."""
    return read_with_mode(path, shown, cap, follow)[0]


def read_with_mode(path, shown, cap=None, follow=True):
    """The bytes of PATH and its mode, opened without blocking and then
    checked on the open descriptor: a regular file, and at most CAP bytes,
    before anything is read. With FOLLOW false a link in the last part is
    refused too. Pack reads the program, outside the plugin folder, this
    way; everything under the plugin folder it reads with open_at."""
    flags = os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0) | (0 if follow else os.O_NOFOLLOW)
    try:
        fd = os.open(path, flags)
    except OSError as e:
        if not follow and os.path.islink(path):
            raise Refused(f"{shown} is a link, not a regular file") from None
        raise Refused(f"{shown}: {e.strerror}") from None
    st = os.fstat(fd)
    if not stat.S_ISREG(st.st_mode) or (cap is not None and st.st_size > cap):
        os.close(fd)
        raise Refused(f"{shown} is not a regular file" if not stat.S_ISREG(st.st_mode)
                      else f"{shown} is more than {cap} bytes")
    with os.fdopen(fd, "rb") as f:
        try:
            return (f.read() if cap is None else f.read(cap + 1)), st.st_mode
        except OSError as e:
            raise Refused(f"{shown}: {e.strerror}") from None


def read_capped(path, shown, cap, follow=True):
    """The bytes of the regular file PATH, refused past CAP bytes before
    anything is read: a FIFO, a device or a huge file reads nothing."""
    data = read_regular(path, shown, cap, follow)
    if len(data) > cap:
        raise Refused(f"{shown} is more than {cap} bytes")
    return data


def check(tarball, annex, repository, program_name, tag, key=None):
    """The vouched set of the tarball at TARBALL, with its `.sha256` beside
    it, as a vouching party reads it before it vouches; the signature
    aside. KEY is the annex's minisign public key file, for `key_sha256`."""
    program_named(program_name)
    repository_named(repository)
    annex_name(annex)
    annex_release(tag)
    name = os.path.basename(tarball)
    if name not in (tarball_name(repository, tag, arch) for arch in ARCHES):
        raise Refused(f"{name} is not named {tarball_name(repository, tag, '<arch>')}, <arch> one of "
                      f"{', '.join(ARCHES)}")
    data = read_capped(tarball, name, COMPRESSED_MAX)
    try:
        line = read_capped(tarball + ".sha256", f"{name}.sha256", 64 + 2 + len(name.encode()) + 1)
    except Refused as e:
        if os.path.lexists(tarball + ".sha256"):
            raise Refused(f"{e}; it is not the line sha256sum writes") from None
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
            digest = key_sha256(read_capped(key, key, KEY_MAX).decode("utf-8"))
        except UnicodeDecodeError as e:
            raise Refused(f"{key}: {e}") from None
    return vouch(data, name, annex, repository, program_name, tag, digest)


# The pack.

DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0)


def open_at(parent, name, shown, folder):
    """NAME, one part of a path, opened from its parent's descriptor PARENT
    without following a link: every folder and file pack reads under the
    plugin folder is reached this way, part by part, so no link anywhere on
    the path is followed, whenever it appears. A folder is opened as a
    folder; a file without blocking, then checked on its descriptor."""
    try:
        fd = os.open(name, DIR_FLAGS if folder else FILE_FLAGS, dir_fd=parent)
    except OSError as e:
        try:
            link = stat.S_ISLNK(os.stat(name, dir_fd=parent, follow_symlinks=False).st_mode)
        except OSError:
            link = False
        if link:
            raise Refused(f"{shown} is a link, not a regular file or a folder, and a package holds those "
                          f"alone") from None
        if e.errno == errno.ENOTDIR and folder:
            raise Refused(f"{shown} is not a folder") from None
        raise Refused(f"{shown}: {e.strerror}") from None
    st = os.fstat(fd)
    if not (stat.S_ISDIR(st.st_mode) if folder else stat.S_ISREG(st.st_mode)):
        os.close(fd)
        raise Refused(f"{shown} is not a folder" if folder else f"{shown} is not a regular file")
    return fd


def read_at(parent, name, shown):
    """The bytes of the file NAME in the folder PARENT, and whether it may
    be run, read from the descriptor open_at gives."""
    fd = open_at(parent, name, shown, folder=False)
    with os.fdopen(fd, "rb") as f:
        try:
            return f.read(), os.fstat(f.fileno()).st_mode & 0o111 != 0
        except OSError as e:
            raise Refused(f"{shown}: {e.strerror}") from None


def kind_at(parent, name, shown):
    """What NAME in PARENT is, without following it: "dir", "file", "link",
    "other", or None when it is not there. Any other failure is a refusal
    naming SHOWN."""
    try:
        mode = os.stat(name, dir_fd=parent, follow_symlinks=False).st_mode
    except FileNotFoundError:
        return None
    except OSError as e:
        raise Refused(f"{shown}: {e.strerror}") from None
    return ("link" if stat.S_ISLNK(mode) else "dir" if stat.S_ISDIR(mode)
            else "file" if stat.S_ISREG(mode) else "other")


def walk(parent, top, where):
    """The folder TOP of the folder PARENT, whole, read part by part from
    descriptors (open_at): its folders, and its files with their bytes and
    whether they may be run, by their paths from PARENT. Regular files and
    folders alone, names in UTF-8, no dot name, no link."""
    folders, files = [], {}

    def visit(fd, rel):
        folders.append(rel)
        for n in sorted(os.listdir(fd)):
            path = f"{rel}/{n}"
            try:
                path.encode("utf-8")
            except UnicodeEncodeError:
                raise Refused(f"{where}/{path!r} is not a name in UTF-8, which a package path is") from None
            kind = kind_at(fd, n, f"{where}/{path}")
            if kind == "link":
                raise Refused(f"{where}/{path} is a link, and a package holds regular files and folders alone")
            if kind not in ("dir", "file"):
                raise Refused(f"{where}/{path} is not a regular file or a folder")
            if n.startswith("."):
                raise Refused(f"{where}/{path} is a dot file or folder, which a package never carries")
            if kind == "dir":
                sub = open_at(fd, n, f"{where}/{path}", folder=True)
                try:
                    visit(sub, path)
                finally:
                    os.close(sub)
            else:
                files[path] = read_at(fd, n, f"{where}/{path}")

    fd = open_at(parent, top, f"{where}/{top}", folder=True)
    try:
        visit(fd, top)
    finally:
        os.close(fd)
    return folders, files


def named_paths(value):
    """Every string in the manifest that names a path under dist/."""
    if isinstance(value, dict):
        for v in value.values():
            yield from named_paths(v)
    elif isinstance(value, list):
        for v in value:
            yield from named_paths(v)
    elif isinstance(value, str) and value.startswith(NAMED_PATHS):
        yield value


def plugin_root(base, folder, annex, release, repo_id, commit):
    """One plugin root as the package holds it, read from BASE, the
    descriptor of plugin/: its folders, and its files with their bytes, the
    packed manifest and the index among them."""
    where = f"plugin/{folder}"
    if not PLUGIN_NAME.fullmatch(folder):
        raise Refused(f"{where} is not a plugin folder: a plugin name is a lower-case letter and up to "
                      f"eleven lower-case letters or digits")
    at = open_at(base, folder, where, folder=True)
    try:
        return plugin_root_at(at, where, folder, annex, release, repo_id, commit)
    finally:
        os.close(at)


def plugin_root_at(at, where, folder, annex, release, repo_id, commit):
    """plugin_root, from AT, the plugin folder's descriptor."""
    manifest = read_json(read_at(at, MANIFEST, f"{where}/{MANIFEST}")[0], f"{where}/{MANIFEST}", finite=True)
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
    dist = kind_at(at, "dist", f"{where}/dist")
    if dist == "link":
        raise Refused(f"{where}/dist is a link, and a package holds regular files and folders alone")
    if dist != "dir":
        raise Refused(f"{where}/dist is not built: run the repository's build first")
    dirs, files = walk(at, "dist", where)
    has_skills = kind_at(at, "skills", f"{where}/skills") is not None
    if skills and not has_skills:
        raise Refused(f"{where}/{MANIFEST} names a skill's folder and {where} holds no skills/")
    if has_skills:
        if not skills:
            raise Refused(f"{where} holds skills/ though its manifest names no skill's folder")
        if kind_at(at, "skills", f"{where}/skills") != "dir":
            raise Refused(f"{where}/skills is not a folder")
        more_dirs, more_files = walk(at, "skills", where)
        skills_held(skills, f"{where}/{MANIFEST}", lambda path: path in more_files)
        skills_named(skills, where, {**{d: False for d in more_dirs}, **{f: True for f in more_files}})
        dirs, files = dirs + more_dirs, {**files, **more_files}
    for path in named_paths(manifest):
        if path not in files:
            raise Refused(f"{where}/{MANIFEST} names {path}, which is not a built file the package carries")
    requires["annex"] = {annex: release}
    manifest["repo_id"], manifest["commit"] = repo_id, commit
    held = {MANIFEST: ((json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode(), False)}
    held.update(files)
    held[INDEX] = ("".join(sum_line(held[p][0], p) for p in sorted(held, key=str.encode)).encode(), False)
    return dirs, held


def plugin_roots(top, annex, release, repo_id, commit):
    """Each plugin root under plugin/ of the repository whose descriptor is
    TOP, read part by part from descriptors; none when there is no plugin/."""
    kind = kind_at(top, FOLDER, FOLDER)
    if kind is None:
        return []
    if kind != "dir":
        raise Refused(f"{FOLDER} is not a folder")
    base = open_at(top, FOLDER, FOLDER, folder=True)
    roots = []
    try:
        listed_names = sorted(os.listdir(base))
        for folder in listed_names:
            try:
                folder.encode("utf-8")
            except UnicodeEncodeError:
                raise Refused(f"{FOLDER}/{folder!r} is not a name in UTF-8") from None
        for folder in sorted(listed_names, key=str.encode):
            if kind_at(base, folder, f"{FOLDER}/{folder}") != "dir":
                raise Refused(f"{FOLDER}/{folder} is directly under plugin/, where only plugin folders sit")
            roots.append((folder, *plugin_root(base, folder, annex, release, repo_id, commit)))
    finally:
        os.close(base)
    return roots


def entry(name, data=None, executable=False):
    info = tarfile.TarInfo(name)
    info.mtime, info.uid, info.gid, info.uname, info.gname = 0, 0, 0, "", ""
    if data is None:
        info.type, info.mode = tarfile.DIRTYPE, 0o755
    else:
        info.size, info.mode = len(data), 0o755 if executable else 0o644
    return info


def pack(root, program, program_name, repository, annex, tag, arch, repo_id, commit, out, more=None):
    """Pack the annex repository ROOT's release for ARCH into OUT, and
    return the tarball's path. MORE holds the further programs, the file
    of each by its name under bin/. Everything is read and checked before
    anything is written."""
    program_named(program_name)
    repository_named(repository)
    annex_name(annex)
    release = annex_release(tag)
    if arch not in ARCHES:
        raise Refused(f"{arch!r} is no architecture: one of {', '.join(ARCHES)}")
    if not (0 < len(repo_id) <= 64) or any(ord(c) < 32 or ord(c) == 127 for c in repo_id):
        raise Refused("repo_id is not one line of 1 to 64 characters: the repository's immutable id")
    if not COMMIT.fullmatch(commit):
        raise Refused(f"commit {commit!r} is not 40 lower-case hex digits: the commit the release is built from")
    more = more or {}
    for one in more:
        if program_named(one) == program_name:
            raise Refused(f"the program {one} is given twice")
    if len(more) >= PROGRAMS_MAX:
        raise Refused(f"these are more than {PROGRAMS_MAX} programs")
    for at in (program, *more.values()):
        if not os.path.lexists(at):
            raise Refused(f"no program at {at}")
    name = tarball_name(repository, tag, arch)
    target = os.path.join(out, name)
    for at in (target, target + ".sha256"):
        if os.path.lexists(at):
            raise Refused(f"{at} is there already, and a pack never overwrites")
    programs, room = {}, PROGRAM_MAX
    for one, at in ((program_name, program), *more.items()):
        programs[one] = read_capped(at, at, room, follow=False)
        room -= len(programs[one])
    roots = []
    try:
        top = os.open(root, os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_CLOEXEC", 0))
    except OSError as e:
        raise Refused(f"{root}: {e.strerror}") from None
    try:
        roots = plugin_roots(top, annex, release, repo_id, commit)
        if kind_at(top, "LICENSE", "LICENSE") != "file":
            raise Refused(f"{root}: the release carries the repository's licence, and no LICENSE regular "
                          f"file is at its root")
        licence = read_at(top, "LICENSE", f"{root}/LICENSE")[0]
    finally:
        os.close(top)
    folder = f"{repository}-{tag}"
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as t:
        t.addfile(entry(f"{folder}/", None))
        main = programs.pop(program_name)
        t.addfile(entry(f"{folder}/{BIN}/{program_name}", main, True), io.BytesIO(main))
        listed = [(f"{folder}/VERSION", (tag + "\n").encode(), False),
                  (f"{folder}/COMMIT", (commit + "\n").encode(), False),
                  (f"{folder}/LICENSE", licence, False)]
        if programs:
            listed.append((f"{folder}/{PROGRAMS}", programs_list({program_name: main, **programs}), False))
            listed += [(f"{folder}/{BIN}/{one}", data, True) for one, data in programs.items()]
        if roots:
            listed.append((f"{folder}/{FOLDER}", None, False))
        for sub, dirs, held in roots:
            base = f"{folder}/{FOLDER}/{sub}"
            listed.append((base, None, False))
            listed += [(f"{base}/{d}", None, False) for d in dirs]
            listed += [(f"{base}/{p}", data, x) for p, (data, x) in held.items()]
        for path, data, x in sorted(listed, key=lambda e: e[0].encode()):
            t.addfile(entry(path, data, x), None if data is None else io.BytesIO(data))
    packed = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=packed, mtime=0, compresslevel=9) as z:
        z.write(raw.getvalue())
    data = packed.getvalue()
    vouch(data, name, annex, repository, program_name, tag)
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


class Once(argparse.Action):
    """An option that takes one value once: the second is refused, where
    argparse would drop the first without a word."""

    def __call__(self, parser, namespace, value, option=None):
        given = getattr(namespace, "given", set())
        if self.dest in given:
            parser.error(f"{self.option_strings[0]} is given twice")
        namespace.given = given | {self.dest}
        setattr(namespace, self.dest, value)


class Further(argparse.Action):
    """`--with-program NAME=FILE`, once for each further program."""

    def __call__(self, parser, namespace, value, option=None):
        name, _, at = value.partition("=")
        if not name or not at:
            parser.error(f"{option} takes NAME=FILE: the program's name under bin/, and the built program")
        more = dict(getattr(namespace, self.dest) or {})
        if name in more:
            parser.error(f"{option} names {name} a second time")
        setattr(namespace, self.dest, {**more, name: at})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pack", help="pack one architecture's program tarball")
    p.add_argument("--root", action=Once, default=".", help="the annex repository, which holds plugin/")
    p.add_argument("--program", action=Once, required=True, help="the built program for ARCH")
    p.add_argument("--with-program", action=Further, metavar="NAME=FILE",
                   help="a further program for ARCH and its name under bin/; once for each")
    p.add_argument("--out", action=Once, required=True, help="the folder the tarball and its .sha256 go to")
    for a in ("--repo-id", "--commit", "--arch"):
        p.add_argument(a, action=Once, required=True)
    c = sub.add_parser("check", help="check a packed tarball as a vouching party does, the signature aside")
    c.add_argument("tarball")
    c.add_argument("--key", action=Once, help="the annex's minisign public key file, for key_sha256")
    for s in (p, c):
        s.add_argument("--annex", action=Once, required=True, help="the annex's name")
        s.add_argument("--repository", action=Once, required=True,
                       help="the repository's own name: it names the release file and its one top folder")
        s.add_argument("--program-name", action=Once, required=True,
                       help="the program's name under bin/ of the top folder")
        s.add_argument("--tag", action=Once, required=True, help="the release tag, vX.Y.Z with an optional prerelease")
    a = ap.parse_args(argv)
    try:
        if a.command == "pack":
            print(pack(a.root, a.program, a.program_name, a.repository, a.annex, a.tag, a.arch, a.repo_id,
                       a.commit, a.out, a.with_program))
        else:
            vouched = check(a.tarball, a.annex, a.repository, a.program_name, a.tag, a.key)
            print(json.dumps(vouched, indent=2))
            print("annex_package: " + SIGNATURE_STEP.format(repository=a.repository, tag=a.tag),
                  file=sys.stderr)
    except Refused as e:
        print(f"annex_package: {e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"annex_package: {e.filename}: {e.strerror}", file=sys.stderr)
        return 1
    except RecursionError:
        print("annex_package: the input nests deeper than this reader follows", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
