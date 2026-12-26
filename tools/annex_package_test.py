#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Tests of tools/annex_package.py, on the template annex in
tools/testdata/annex-template/ and on tarballs made here. No network. Run:
python3 -I -m unittest discover -s tools -p '*_test.py'"""

import base64
import gzip
import hashlib
import io
import json
import os
import shutil
import sys
import tarfile
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import annex_package  # noqa: E402

TEMPLATE = os.path.join(HERE, "testdata", "annex-template")
MANIFEST_NAME = "tehas-plugin.json"
ANNEX, REPOSITORY, PROGRAM, TAG = "template", "tehas-annex-template", "tehas-template", "v1.2.0-rc.3"
REPO_ID, COMMIT = "R_kgDOTemplate", "0123456789abcdef0123456789abcdef01234567"
TOP = f"{REPOSITORY}-{TAG}"
TARBALL = f"{REPOSITORY}-{TAG}-linux-x86_64.tar.gz"
# The tar of the template with one program, as the tool wrote it before it took more.
ONE_PROGRAM = "747c482135fe53bb0df700a8cd73fae789adddaf0ecd49a920aa6f1c9558cd18"
# The files the template's plugin root holds in its package, the index aside.
PACKED = ["dist/view/index.html", "dist/view/notes.js", "skills/notes/SKILL.md", "tehas-plugin.json"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build(root):
    """The template's build: src/ copied to dist/, as a real annex's build
    command would write it. dist/ is never tracked, so the test makes it."""
    for plugin in os.listdir(os.path.join(root, "plugin")):
        at = os.path.join(root, "plugin", plugin)
        shutil.copytree(os.path.join(at, "src"), os.path.join(at, "dist"))


def tgz(entries, members=1, after=b""):
    """A gzipped tar of ENTRIES, each (name, kind, data): kind 'f' a file,
    a number a file of that mode, 'd' a folder, 'l' a symbolic link to data.
    Owners 0, time 0."""
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as t:
        for name, kind, data in entries:
            info = tarfile.TarInfo(name)
            info.mtime = 0
            if kind == "d":
                info.type, info.mode = tarfile.DIRTYPE, 0o755
                t.addfile(info)
            elif kind == "l":
                info.type, info.linkname = tarfile.SYMTYPE, data
                t.addfile(info)
            else:
                info.size, info.mode = len(data), kind if isinstance(kind, int) else 0o644
                t.addfile(info, io.BytesIO(data))
    body = raw.getvalue() + after
    if members == 1:
        return gzip.compress(body, mtime=0)
    half = len(body) // 2
    return gzip.compress(body[:half], mtime=0) + gzip.compress(body[half:], mtime=0)


def manifest(name="notes", **over):
    m = {"plugin": 2, "name": name, "requires": {"annex": {ANNEX: "1.2"}},
         "repo_id": REPO_ID, "commit": COMMIT}
    m.update(over)
    return (json.dumps(m, indent=2) + "\n").encode()


def root(name="notes", files=None, index=None, folder=None):
    """The entries of one plugin root: FILES (path to bytes, relative to the
    root) and an index written over them, unless INDEX is given."""
    folder = folder or name
    files = {"tehas-plugin.json": manifest(name), "dist/view/index.html": b"<!doctype html>\n"} \
        if files is None else files
    if index is None:
        index = "".join(f"{sha(files[p])}  {p}\n" for p in sorted(files, key=str.encode)).encode()
    entries = [(f"plugin/{folder}/", "d", b"")]
    entries += [(f"plugin/{folder}/{p}", "f", b) for p, b in sorted(files.items())]
    entries.append((f"plugin/{folder}/{annex_package.INDEX}", "f", index))
    return entries


def package(*roots, program=b"#!/bin/sh\n"):
    """The entries of a whole release tarball: the one top folder with
    VERSION, COMMIT, LICENSE and the program in bin/, and the plugin
    roots under plugin/."""
    entries = [(f"{TOP}/", "d", b""),
               (f"{TOP}/VERSION", "f", (TAG + "\n").encode()),
               (f"{TOP}/COMMIT", "f", (COMMIT + "\n").encode()),
               (f"{TOP}/LICENSE", "f", b"Apache-2.0\n"),
               (f"{TOP}/bin/{PROGRAM}", "f", program),
               (f"{TOP}/plugin/", "d", b"")]
    for r in roots:
        entries += [(f"{TOP}/{path}", kind, data) for path, kind, data in r]
    return entries


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.tree = os.path.join(self.tmp, "tree")
        shutil.copytree(TEMPLATE, self.tree)
        with open(os.path.join(self.tree, "LICENSE"), "w", encoding="utf-8") as f:
            f.write("Apache-2.0\n")
        build(self.tree)
        self.program = os.path.join(self.tmp, "program")
        with open(self.program, "wb") as f:
            f.write(b"#!/bin/sh\necho template\n")
        self.out = os.path.join(self.tmp, "out")

    def pack(self, **over):
        args = dict(root=self.tree, program=self.program, program_name=PROGRAM, repository=REPOSITORY,
                    annex=ANNEX, tag=TAG, arch="x86_64", repo_id=REPO_ID, commit=COMMIT, out=self.out)
        args.update(over)
        return annex_package.pack(**args)

    def refused_pack(self, said, **over):
        with self.assertRaises(annex_package.Refused) as e:
            self.pack(**over)
        self.assertIn(said, str(e.exception))
        self.assertFalse(os.path.exists(self.out), "a refused pack leaves files")

    def write(self, entries, name=TARBALL, sums=True, **kw):
        data = entries if isinstance(entries, bytes) else tgz(entries, **kw)
        os.makedirs(self.out, exist_ok=True)
        at = os.path.join(self.out, name)
        with open(at, "wb") as f:
            f.write(data)
        if sums:
            with open(at + ".sha256", "w", encoding="utf-8") as f:
                f.write(f"{sha(data)}  {name}\n")
        return at

    def check(self, at, **over):
        args = dict(annex=ANNEX, repository=REPOSITORY, program_name=PROGRAM, tag=TAG)
        args.update(over)
        return annex_package.check(at, **args)

    def refused_check(self, at, said, **over):
        with self.assertRaises(annex_package.Refused) as e:
            self.check(at, **over)
        self.assertIn(said, str(e.exception))


class Release(unittest.TestCase):
    def test_the_release_is_the_tags_major_and_minor(self):
        for tag, release in [("v1.2.0", "1.2"), ("v2.0.0-rc.3", "2.0"), ("v10.11.12-alpha.1", "10.11"),
                             ("v0.1.0-beta.12", "0.1")]:
            self.assertEqual(annex_package.annex_release(tag), release)

    def test_a_tag_of_another_shape_is_refused(self):
        for tag in ["1.2.0", "v1.2", "v1.2.0-dev.1", "v1.2.0-rc", "v1.2.0-rc.01", "v01.2.0", "v1.2.0-RC.1",
                    "v1.2.0-rc.1.2", "v1.2.0+build"]:
            with self.assertRaises(annex_package.Refused, msg=tag):
                annex_package.annex_release(tag)

    def test_the_repository_name_grammar(self):
        for name in ["tehas-annex-obeya", "a", "template", "a-b", "a1-b2", "annex", "x" * 64]:
            annex_package.repository_named(name)
        for name in ["", "1a", "-a", "a-", "a--b", "A", "a_b", "x" * 65]:
            with self.assertRaises(annex_package.Refused, msg=name):
                annex_package.repository_named(name)

    def test_the_annex_name_grammar(self):
        for name in ["obeya", "a", "template", "a-b", "a1-b2", "x" * 64]:
            annex_package.annex_name(name)
        for name in ["annex", "", "1a", "-a", "a-", "a--b", "A", "a_b", "x" * 65]:
            with self.assertRaises(annex_package.Refused, msg=name):
                annex_package.annex_name(name)

    def test_the_key_digest_is_over_the_decoded_key(self):
        raw = b"Ed" + bytes(range(8)) + bytes(range(32))
        key = f"untrusted comment: minisign public key\n{base64.b64encode(raw).decode()}\n"
        self.assertEqual(annex_package.key_sha256(key), sha(raw))
        self.assertEqual(annex_package.key_sha256(key.replace("\n", "\r\n")), sha(raw))
        with self.assertRaises(annex_package.Refused):
            annex_package.key_sha256("untrusted comment: x\n" + base64.b64encode(raw[:41]).decode() + "\n")
        with self.assertRaises(annex_package.Refused):
            annex_package.key_sha256("untrusted comment: x\n")


class Pack(Case):
    def test_the_template_annex_packs_and_checks(self):
        at = self.pack()
        self.assertEqual(os.path.basename(at), TARBALL)
        self.assertEqual(sorted(os.listdir(self.out)), [TARBALL, TARBALL + ".sha256"])
        with open(at, "rb") as f:
            data = f.read()
        with open(at + ".sha256", encoding="utf-8") as f:
            self.assertEqual(f.read(), f"{sha(data)}  {TARBALL}\n")
        with tarfile.open(at) as t:
            members = t.getmembers()
            names = [m.name for m in members]
            self.assertEqual(names[0], TOP, "the one top folder comes first")
            self.assertEqual(names[1], f"{TOP}/bin/{PROGRAM}", "the program comes next")
            want = [TOP, f"{TOP}/VERSION", f"{TOP}/COMMIT", f"{TOP}/LICENSE", f"{TOP}/bin/{PROGRAM}"]
            want += [f"{TOP}/plugin", f"{TOP}/plugin/notes", f"{TOP}/plugin/notes/dist",
                     f"{TOP}/plugin/notes/dist/view", f"{TOP}/plugin/notes/skills",
                     f"{TOP}/plugin/notes/skills/notes"]
            want += [f"{TOP}/plugin/notes/{p}" for p in PACKED + [annex_package.INDEX]]
            self.assertEqual(sorted(names), sorted(want))
            self.assertFalse([n for n in names if "/src" in n or "prototype" in n],
                             "source and the prototype stay in the repository")
            for m in members:
                self.assertEqual((m.uid, m.gid, m.mtime), (0, 0, 0), m.name)
            self.assertEqual(t.getmember(f"{TOP}/bin/{PROGRAM}").mode, 0o755)
            files = {m.name: t.extractfile(m).read() for m in members if m.isreg()}
        self.assertEqual(files[f"{TOP}/VERSION"], (TAG + "\n").encode())
        self.assertEqual(files[f"{TOP}/COMMIT"], (COMMIT + "\n").encode())
        self.assertEqual(files[f"{TOP}/LICENSE"], b"Apache-2.0\n")
        packed = json.loads(files[f"{TOP}/plugin/notes/tehas-plugin.json"])
        self.assertEqual(packed["requires"], {"annex": {ANNEX: "1.2"}})
        self.assertEqual((packed["repo_id"], packed["commit"]), (REPO_ID, COMMIT))
        with open(os.path.join(TEMPLATE, "plugin/notes/tehas-plugin.json"), encoding="utf-8") as f:
            source = json.load(f)
        self.assertEqual({k: v for k, v in packed.items() if k not in ("requires", "repo_id", "commit")},
                         source, "the claim is all the pack adds to the manifest")
        index = files[f"{TOP}/plugin/notes/{annex_package.INDEX}"]
        self.assertEqual(index.decode(),
                         "".join(f"{sha(files[f'{TOP}/plugin/notes/{p}'])}  {p}\n" for p in PACKED))
        said = self.check(at)
        self.assertEqual(said, {"annex": ANNEX, "tag": TAG, "annex_release": "1.2", "plugins": [
            {"name": "notes", "repo_id": REPO_ID, "commit": COMMIT, "package_sha256": sha(index)}]})

    def test_the_pack_is_the_same_bytes_every_time(self):
        first = self.pack()
        with open(first, "rb") as f:
            once = f.read()
        shutil.rmtree(self.out)
        for path, _, names in os.walk(self.tree):
            for n in names:
                os.utime(os.path.join(path, n), (1, 1))
        with open(self.pack(), "rb") as f:
            self.assertEqual(f.read(), once)

    def test_the_vouched_set_names_the_key_when_given(self):
        raw = b"Ed" + bytes(40)
        key = os.path.join(self.tmp, "release.pub")
        with open(key, "w", encoding="utf-8") as f:
            f.write(f"untrusted comment: minisign public key\n{base64.b64encode(raw).decode()}\n")
        said = annex_package.check(self.pack(), annex=ANNEX, repository=REPOSITORY, program_name=PROGRAM,
                                   tag=TAG, key=key)
        self.assertEqual(list(said), ["annex", "tag", "annex_release", "key_sha256", "plugins"],
                         "the fields in the vouching party's order")
        self.assertEqual(said["key_sha256"], sha(raw))

    def test_an_annex_with_no_plugin_folder_packs_the_program_alone(self):
        shutil.rmtree(os.path.join(self.tree, "plugin"))
        at = self.pack()
        with tarfile.open(at) as t:
            self.assertEqual(t.getnames(), [TOP, f"{TOP}/bin/{PROGRAM}", f"{TOP}/COMMIT",
                                            f"{TOP}/LICENSE", f"{TOP}/VERSION"])
        self.assertEqual(self.check(at)["plugins"], [])

    def test_the_aarch64_pack_is_named_for_it(self):
        at = self.pack(arch="aarch64")
        self.assertEqual(os.path.basename(at), f"{REPOSITORY}-{TAG}-linux-aarch64.tar.gz")
        self.check(at)

    def test_bad_inputs_are_refused(self):
        self.refused_pack("release tag", tag="1.2.0")
        self.refused_pack("annex name", annex="annex")
        self.refused_pack("architecture", arch="riscv64")
        self.refused_pack("commit", commit="0123")
        self.refused_pack("commit", commit=COMMIT.upper())
        self.refused_pack("repo_id", repo_id="")
        self.refused_pack("repo_id", repo_id="R_x\nR_y")
        self.refused_pack("repo_id", repo_id="R" * 65)
        self.refused_pack("program name", program_name="plugin")
        self.refused_pack("program name", program_name="../x")
        self.refused_pack("repository name", repository="Annex")
        self.refused_pack("repository name", repository="")
        self.refused_pack("no program", program=os.path.join(self.tmp, "missing"))

    def test_a_repository_without_a_licence_is_refused(self):
        os.remove(os.path.join(self.tree, "LICENSE"))
        self.refused_pack("LICENSE")

    def test_a_program_that_is_a_link_is_refused(self):
        link = os.path.join(self.tmp, "link")
        os.symlink(self.program, link)
        self.refused_pack("not a regular file", program=link)

    def edit_manifest(self, **over):
        at = os.path.join(self.tree, "plugin/notes/tehas-plugin.json")
        with open(at, encoding="utf-8") as f:
            m = json.load(f)
        m.update(over)
        with open(at, "w", encoding="utf-8") as f:
            json.dump(m, f)

    def test_a_source_manifest_that_writes_the_claim_is_refused(self):
        for over, said in [({"repo_id": REPO_ID}, "repo_id"), ({"commit": COMMIT}, "commit"),
                           ({"requires": {"annex": {ANNEX: "1.2"}}}, "requires.annex")]:
            with self.subTest(said):
                at = os.path.join(self.tree, "plugin/notes/tehas-plugin.json")
                with open(at, "rb") as f:
                    kept = f.read()
                self.edit_manifest(**over)
                self.refused_pack(said)
                with open(at, "wb") as f:
                    f.write(kept)

    def test_a_manifest_that_is_not_one_object_is_refused(self):
        at = os.path.join(self.tree, "plugin/notes/tehas-plugin.json")
        for text, said in [("[]", "not a JSON object"), ("{", "does not read"),
                           ('{"name": "notes", "name": "other"}', "held twice"),
                           ('{"name": "notes", "requires": []}', "requires")]:
            with self.subTest(text):
                with open(at, "w", encoding="utf-8") as f:
                    f.write(text)
                self.refused_pack(said)

    # The laws of the no-follow walk. Each case is a test of its own and
    # swaps one part of the plugin tree for a link to a copy outside the
    # tree whose files say OUTSIDE (the copy a whole, valid plugin, so only
    # a packer that follows the link could pack it), at the exact open of
    # that part: when pack opens that name from that folder. The pack must
    # be refused by the check made on the open itself, and hold nothing
    # from outside.

    OPEN_REFUSAL = "is a link, not a regular file or a folder"

    def outside_copy(self, part):
        """A copy of plugin/notes/PART outside the tree, every file in it but
        the manifest saying OUTSIDE."""
        source = os.path.join(self.tree, "plugin/notes", part)
        at = os.path.join(self.tmp, "outside", part)
        if os.path.isdir(source):
            shutil.copytree(source, at)
            files = [os.path.join(d, n) for d, _, ns in os.walk(at) for n in ns]
        else:
            os.makedirs(os.path.dirname(at), exist_ok=True)
            shutil.copyfile(source, at)
            files = [at]
        for f in files:
            if os.path.basename(f) != MANIFEST_NAME:
                with open(f, "w", encoding="utf-8") as h:
                    h.write("OUTSIDE\n")
        return at

    def swap_at_open(self, part):
        """Swap plugin/notes/PART for a link to its outside copy right before
        pack opens it: the open of its last name, from its parent folder."""
        at = os.path.normpath(os.path.join(self.tree, "plugin/notes", part))
        parent, name = os.path.dirname(at), os.path.basename(at)
        target = self.outside_copy(part)
        real, done = os.open, []

        def opened(path, *args, dir_fd=None, **kw):
            path_s = os.fsdecode(path)
            where = (os.path.realpath(f"/proc/self/fd/{dir_fd}") if dir_fd is not None
                     else os.path.dirname(os.path.realpath(path_s)))
            if not done and os.path.basename(path_s) == name and where == os.path.realpath(parent):
                done.append(path_s)
                os.rename(at, at + ".kept")
                os.symlink(target, at)
            return real(path, *args, dir_fd=dir_fd, **kw)
        os.open = opened
        self.addCleanup(setattr, os, "open", real)
        return done

    def law(self, part):
        done = self.swap_at_open(part)
        try:
            at = self.pack()
        except annex_package.Refused as e:
            self.assertTrue(done, f"the swap of {part} never fired")
            self.assertIn(self.OPEN_REFUSAL, str(e))
            self.assertIn(os.path.normpath(os.path.join("plugin/notes", part)), str(e))
            return
        with tarfile.open(at) as t:
            for m in t.getmembers():
                if m.isreg():
                    self.assertNotIn(b"OUTSIDE", t.extractfile(m).read(), m.name)
        self.fail(f"pack took {part} swapped for a link at its open (fired: {bool(done)})")

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc to name a descriptor's folder")
    def test_law_a_parent_folder_dist_view_swapped_at_its_open(self):
        self.law("dist/view")

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc to name a descriptor's folder")
    def test_law_a_parent_folder_skills_notes_swapped_at_its_open(self):
        self.law("skills/notes")

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc to name a descriptor's folder")
    def test_law_the_plugin_folder_swapped_at_its_open(self):
        self.law(".")

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc to name a descriptor's folder")
    def test_law_the_last_part_dist_swapped_at_its_open(self):
        self.law("dist")

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc to name a descriptor's folder")
    def test_law_the_last_part_skills_swapped_at_its_open(self):
        self.law("skills")

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc to name a descriptor's folder")
    def test_law_the_last_part_a_dist_file_swapped_at_its_open(self):
        self.law("dist/view/notes.js")

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc to name a descriptor's folder")
    def test_law_the_last_part_a_skill_file_swapped_at_its_open(self):
        self.law("skills/notes/SKILL.md")

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc to name a descriptor's folder")
    def test_a_file_swapped_for_a_fifo_at_its_open_is_refused(self):
        at = os.path.join(self.tree, "plugin/notes/dist/view/notes.js")
        real, done = os.open, []

        def opened(path, *args, dir_fd=None, **kw):
            if not done and os.fsdecode(path) == "notes.js" and dir_fd is not None:
                done.append(path)
                os.remove(at)
                os.mkfifo(at)
            return real(path, *args, dir_fd=dir_fd, **kw)
        os.open = opened
        self.addCleanup(setattr, os, "open", real)
        self.refused_pack("not a regular file")
        self.assertTrue(done)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root searches every folder")
    def test_a_folder_that_cannot_be_searched_is_a_named_refusal(self):
        at = os.path.join(self.tree, "plugin/notes/dist/view")
        os.chmod(at, 0o600)
        self.addCleanup(os.chmod, at, 0o755)
        self.refused_pack("dist/view")

    def test_the_program_cap_is_checked_before_reading(self):
        old = annex_package.PROGRAM_MAX
        annex_package.PROGRAM_MAX = 4
        self.addCleanup(setattr, annex_package, "PROGRAM_MAX", old)
        fdopen = os.fdopen

        def no_read(*args, **kw):
            raise AssertionError("the program was opened for reading before its size was checked")
        os.fdopen = no_read
        try:
            self.refused_pack("more than 4 bytes")
        finally:
            os.fdopen = fdopen

    def test_a_number_too_large_for_a_float_is_a_named_refusal(self):
        at = os.path.join(self.tree, "plugin/notes/tehas-plugin.json")
        with open(at, encoding="utf-8") as f:
            text = f.read()
        with open(at, "w", encoding="utf-8") as f:
            f.write(text.replace('"plugin": 2', '"weight": 1e400, "plugin": 2'))
        self.refused_pack("a number too large")

    def test_a_skill_named_twice_is_refused(self):
        self.edit_manifest(skills=["skills/notes", "skills/notes/SKILL.md"])
        self.refused_pack("twice")

    def test_a_manifest_that_is_a_link_is_refused(self):
        at = os.path.join(self.tree, "plugin/notes/tehas-plugin.json")
        os.rename(at, os.path.join(self.tmp, "outside.json"))
        os.symlink(os.path.join(self.tmp, "outside.json"), at)
        self.refused_pack("not a regular file")

    def test_a_program_that_is_a_fifo_is_refused(self):
        fifo = os.path.join(self.tmp, "fifo")
        os.mkfifo(fifo)
        self.refused_pack("not a regular file", program=fifo)

    def test_a_manifest_nested_too_deep_is_a_named_refusal(self):
        at = os.path.join(self.tree, "plugin/notes/tehas-plugin.json")
        with open(at, encoding="utf-8") as f:
            text = f.read()
        for depth in (1500, 100000):
            with self.subTest(depth):
                with open(at, "w", encoding="utf-8") as f:
                    f.write(text.replace('"plugin": 2', '"deep": ' + "[" * depth + "]" * depth + ', "plugin": 2'))
                self.refused_pack("deep")

    def test_a_manifest_naming_another_plugin_is_refused(self):
        self.edit_manifest(name="other")
        self.refused_pack("plugin/<name>")

    def test_a_folder_name_outside_the_grammar_is_refused(self):
        os.rename(os.path.join(self.tree, "plugin/notes"), os.path.join(self.tree, "plugin/Notes"))
        self.refused_pack("plugin name")

    def test_a_file_directly_under_plugin_is_refused(self):
        with open(os.path.join(self.tree, "plugin/README.md"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.refused_pack("directly under plugin/")

    def test_an_unbuilt_plugin_is_refused(self):
        shutil.rmtree(os.path.join(self.tree, "plugin/notes/dist"))
        self.refused_pack("not built")

    def test_a_named_file_that_is_not_built_is_refused(self):
        os.remove(os.path.join(self.tree, "plugin/notes/dist/view/index.html"))
        self.refused_pack("dist/view/index.html")

    def test_a_link_or_a_dot_file_under_dist_is_refused(self):
        dist = os.path.join(self.tree, "plugin/notes/dist")
        os.symlink("/etc/hostname", os.path.join(dist, "view/host"))
        self.refused_pack("dist/view/host")
        os.remove(os.path.join(dist, "view/host"))
        with open(os.path.join(dist, ".env"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.refused_pack("dist/.env")

    def test_dist_that_is_a_link_is_refused(self):
        at = os.path.join(self.tree, "plugin/notes")
        os.rename(os.path.join(at, "dist"), os.path.join(at, "built"))
        os.symlink("built", os.path.join(at, "dist"))
        self.refused_pack("dist is a link")

    def test_dist_is_packed_whole(self):
        dist = os.path.join(self.tree, "plugin/notes/dist")
        for folder in ["node_modules/x", "prototype", "view/tests"]:
            os.makedirs(os.path.join(dist, folder))
            with open(os.path.join(dist, folder, "a.js"), "w", encoding="utf-8") as f:
                f.write("x\n")
        with open(os.path.join(dist, "view", "prototype"), "w", encoding="utf-8") as f:
            f.write("x\n")
        with tarfile.open(self.pack()) as t:
            names = set(t.getnames())
        for path in ["dist/node_modules/x/a.js", "dist/prototype/a.js", "dist/view/tests/a.js", "dist/view/prototype"]:
            self.assertIn(f"{TOP}/plugin/notes/{path}", names)

    def test_a_file_name_not_in_utf8_is_a_named_refusal(self):
        name = os.path.join(os.fsencode(self.tree), b"plugin/notes/dist/view/\xff.js")
        with open(name, "wb") as f:
            f.write(b"x")
        self.refused_pack("UTF-8")

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root reads every file")
    def test_an_unreadable_file_is_a_named_refusal(self):
        at = os.path.join(self.tree, "plugin/notes/dist/view/notes.js")
        os.chmod(at, 0)
        self.addCleanup(os.chmod, at, 0o644)
        self.refused_pack("notes.js")

    def test_skills_null_is_no_skills(self):
        shutil.rmtree(os.path.join(self.tree, "plugin/notes/skills"))
        self.edit_manifest(skills=None)
        self.check(self.pack())

    def test_a_skill_named_by_its_folder_or_its_file_packs(self):
        for skills in (["skills/notes"], ["skills/notes/SKILL.md"]):
            with self.subTest(skills):
                self.edit_manifest(skills=skills)
                self.check(self.pack())
                shutil.rmtree(self.out)

    def test_a_skill_folder_without_skill_md_is_refused(self):
        os.remove(os.path.join(self.tree, "plugin/notes/skills/notes/SKILL.md"))
        with open(os.path.join(self.tree, "plugin/notes/skills/notes/README.md"), "w", encoding="utf-8") as f:
            f.write("x\n")
        for skills in (["skills/notes"], ["skills/notes/README.md"]):
            with self.subTest(skills):
                self.edit_manifest(skills=skills)
                self.refused_pack("SKILL.md")

    def test_a_skill_path_outside_the_grammar_is_refused(self):
        for skills in (["notes"], ["skills/notes", ".."], ["skills/../x"], ["skills/./x"], ["skills"],
                       ["skills/notes", "skills/no tes"], ["skills/notes/"], ["skills//SKILL.md"],
                       ["skills/notes/a/SKILL.md"]):
            with self.subTest(skills):
                self.edit_manifest(skills=skills)
                self.refused_pack("skill")

    def test_a_named_skill_file_that_is_not_there_is_refused(self):
        self.edit_manifest(skills=["skills/notes/OTHER.md"])
        self.refused_pack("skills/notes/OTHER.md")

    def test_skills_must_match_the_manifest(self):
        shutil.rmtree(os.path.join(self.tree, "plugin/notes/skills"))
        self.refused_pack("skills/")
        os.makedirs(os.path.join(self.tree, "plugin/notes/skills/notes"))
        self.edit_manifest(skills=[])
        self.refused_pack("skills/")

    def test_a_skill_the_manifest_does_not_name_is_refused(self):
        os.makedirs(os.path.join(self.tree, "plugin/notes/skills/other"))
        self.refused_pack("skills/other")

    def test_the_pack_never_overwrites(self):
        self.pack()
        with self.assertRaises(annex_package.Refused) as e:
            self.pack()
        self.assertIn("already", str(e.exception))


class Check(Case):
    def test_a_well_formed_package_holds(self):
        at = self.write(package(root()))
        said = self.check(at)
        self.assertEqual([p["name"] for p in said["plugins"]], ["notes"])

    # The law of the top folder: one folder of the release's name, the
    # program in bin/, VERSION, COMMIT and LICENSE at its top, plugin/
    # below, and nothing else.

    def test_a_flat_package_is_refused(self):
        flat = [(PROGRAM, "f", b"#!/bin/sh\n"), ("plugin/", "d", b"")] + root()
        self.refused_check(self.write(flat), "top folder")

    def test_another_top_folder_is_refused(self):
        entries = [(p.replace(f"{TOP}/", "tehas-other-v1.2.0/", 1), kind, data)
                   for p, kind, data in package(root())]
        self.refused_check(self.write(entries), "top folder")

    def test_a_second_thing_beside_the_top_folder_is_refused(self):
        self.refused_check(self.write(package(root()) + [("other/", "d", b"")]), "top folder")

    def test_a_file_beside_the_four_at_the_top_is_refused(self):
        self.refused_check(self.write(package(root()) + [(f"{TOP}/README", "f", b"")]), "may hold")

    def test_a_second_program_in_bin_is_refused(self):
        self.refused_check(self.write(package(root()) + [(f"{TOP}/bin/other", "f", b"")]), "bin/ holds")

    def test_the_top_files_are_required(self):
        for missing in annex_package.TOP_FILES:
            with self.subTest(missing):
                entries = [e for e in package(root()) if e[0] != f"{TOP}/{missing}"]
                self.refused_check(self.write(entries), f"holds no {missing}")

    def test_a_top_file_that_is_a_folder_is_refused(self):
        for kind_entry in annex_package.TOP_FILES:
            with self.subTest(kind_entry):
                entries = [(p, "d" if p == f"{TOP}/{kind_entry}" else kind, b"" if p == f"{TOP}/{kind_entry}"
                           else data) for p, kind, data in package(root())]
                self.refused_check(self.write(entries), "not a regular file")

    def test_a_VERSION_that_is_not_the_tag_is_refused(self):
        for body in [b"", b"v9.9.9\n", TAG.encode(), (TAG + "\n").encode() + b"\n"]:
            with self.subTest(body):
                entries = [(p, kind, body if p == f"{TOP}/VERSION" else data)
                           for p, kind, data in package(root())]
                self.refused_check(self.write(entries), "VERSION")

    def test_a_COMMIT_that_is_not_a_commit_is_refused(self):
        for body in [b"", b"nope\n", COMMIT.encode(), (COMMIT + "\n").encode() + b"\n",
                    (COMMIT.upper() + "\n").encode()]:
            with self.subTest(body):
                entries = [(p, kind, body if p == f"{TOP}/COMMIT" else data)
                           for p, kind, data in package(root())]
                self.refused_check(self.write(entries), "COMMIT")

    def test_a_top_file_held_twice_is_refused(self):
        for twice in annex_package.TOP_FILES:
            with self.subTest(twice):
                self.refused_check(self.write(package(root()) + [(f"{TOP}/{twice}", "f", b"")]), "twice")

    def test_a_skill_folder_the_manifest_does_not_name_is_refused(self):
        files = {"tehas-plugin.json": manifest(skills=["skills/notes"]), "skills/notes/SKILL.md": b"---\n",
                 "skills/other/SKILL.md": b"---\n"}
        self.refused_check(self.write(package(root(files=files))), "skills/other")
        files = {"tehas-plugin.json": manifest(skills=["skills/notes"]), "skills/notes/SKILL.md": b"---\n",
                 "skills/stray.md": b"x"}
        self.refused_check(self.write(package(root(files=files))), "skills/stray.md")

    def test_a_skill_named_twice_is_refused(self):
        files = {"tehas-plugin.json": manifest(skills=["skills/notes", "skills/notes/SKILL.md"]),
                 "skills/notes/SKILL.md": b"---\n"}
        self.refused_check(self.write(package(root(files=files))), "twice")

    def test_a_skill_named_by_its_folder_holds(self):
        files = {"tehas-plugin.json": manifest(skills=["skills/notes"]), "skills/notes/SKILL.md": b"---\n"}
        self.check(self.write(package(root(files=files))))

    def test_two_plugins_of_one_build_hold(self):
        at = self.write(package(root(), root("rooms", files={"tehas-plugin.json": manifest("rooms")})))
        self.assertEqual([p["name"] for p in self.check(at)["plugins"]], ["notes", "rooms"])

    def test_the_name_and_the_sum_file(self):
        self.refused_check(self.write(package(root()), name="other.tar.gz"), "not named")
        at = self.write(package(root()), sums=False)
        self.refused_check(at, ".sha256")
        with open(at + ".sha256", "w", encoding="utf-8") as f:
            f.write(f"{'0' * 64}  {TARBALL}\n")
        self.refused_check(at, "SHA-256")
        with open(at + ".sha256", "w", encoding="utf-8") as f:
            f.write(f"{'0' * 64} {TARBALL}\n")
        self.refused_check(at, "sha256sum")

    def test_the_archive_rules(self):
        cases = [
            (package(root()) + [(f"{TOP}/plugin/notes/dist/x", "l", "/etc/passwd")],
             "not a regular file or a folder"),
            (package(root()) + [(f"{TOP}/plugin/notes/dist/../x", "f", b"")], "plain path"),
            (package(root()) + [(f"{TOP}/plugin/notes/dist//x", "f", b"")], "plain path"),
            (package(root()) + [(f"{TOP}/plugin/notes/dist\\x", "f", b"")], "plain path"),
            (package(root()) + [(f"{TOP}/plugin/notes/dist/view/index.html", "f", b"")], "twice"),
            (package(root()) + [(f"{TOP}/README", "f", b"")], "may hold"),
            ([(f"{TOP}/plugin/", "d", b"")] + [(f"{TOP}/{p}", k, d) for p, k, d in root()], "holds no"),
            (package(root()) + [(f"{TOP}/bin/{PROGRAM}", "f", b"")], "more than"),
            ([(f"bin/{PROGRAM}", "l", "/bin/sh")], "not a regular file"),
        ]
        for entries, said in cases:
            with self.subTest(said):
                self.refused_check(self.write(entries), said)

    def test_one_gzip_member_and_nothing_after_the_tar(self):
        self.refused_check(self.write(package(root()), members=2), "gzip member")
        self.refused_check(self.write(package(root()), after=b"\0" * 1024 + b"x"), "after the end")

    def test_bytes_that_are_not_a_tarball(self):
        self.refused_check(self.write(b"not gzip"), "does not read")
        self.refused_check(self.write(gzip.compress(b"x" * 600, mtime=0)), "does not read")

    def test_the_root_holds_what_a_release_package_holds(self):
        for files, said in [
            ({"tehas-plugin.json": manifest(), "src/a.js": b""}, "src/"),
            ({"tehas-plugin.json": manifest(), "README.md": b""}, "README.md"),
            ({"tehas-plugin.json": manifest(), "skills/notes/SKILL.md": b""}, "skills/"),
            ({"tehas-plugin.json": manifest(skills=["skills/notes/SKILL.md"])}, "skills/"),
            ({"tehas-plugin.json": manifest(skills=[".."]), "skills/x": b""}, "skill"),
            ({"tehas-plugin.json": manifest(skills=["skills/notes"]), "skills/notes/README.md": b""}, "SKILL.md"),
        ]:
            with self.subTest(said):
                self.refused_check(self.write(package(root(files=files))), said)

    def test_a_folder_without_a_manifest_or_named_otherwise(self):
        self.refused_check(self.write(package([("plugin/empty/", "d", b"")])), "holds no tehas-plugin.json")
        self.refused_check(self.write(package(root(folder="other"))), "plugin/<name>")
        self.refused_check(self.write(package(root(folder="Notes", name="Notes"))), "plugin name")
        self.refused_check(self.write(package() + [(f"{TOP}/plugin/x.json", "f", b"")]),
                           "directly under plugin/")

    def test_the_index(self):
        files = {"tehas-plugin.json": manifest(), "dist/a": b"a", "dist/b": b"b"}
        line = {p: f"{sha(b)}  {p}\n" for p, b in files.items()}
        good = line["dist/a"] + line["dist/b"] + line["tehas-plugin.json"]
        cases = [
            (good[:-1], "newline"),
            (line["dist/b"] + line["dist/a"] + line["tehas-plugin.json"], "sorted"),
            (good + line["dist/b"], "sorted"),
            (line["dist/a"] + line["tehas-plugin.json"], "not in its index"),
            (line["dist/a"] + line["dist/b"] + f"{sha(b'')}  dist/c\n" + line["tehas-plugin.json"],
             "does not hold"),
            (good.replace(sha(b"a"), sha(b"x")), "not the digest"),
            (good + f"{sha(b'')}  {annex_package.INDEX}\n", "itself"),
            (good.replace("  dist/a", " dist/a"), "sha256sum"),
            (good + "\n", "sha256sum"),
            (f"{sha(b'a')}  dist/../a\n" + line["dist/b"] + line["tehas-plugin.json"], "plain"),
        ]
        for index, said in cases:
            with self.subTest(said):
                self.refused_check(self.write(package(root(files=files, index=index.encode()))), said)

    def test_the_claim(self):
        for m, said in [
            (manifest(requires={}), "requires.annex is needed"),
            (manifest(requires={"annex": {}}), "requires.annex is needed"),
            (manifest(requires={"annex": {ANNEX: "1.2", "other": "1.2"}}), "one key"),
            (manifest(requires={"annex": {"other": "1.2"}}), "names other"),
            (manifest(requires={"annex": {ANNEX: "1.2.0"}}), "the release is 1.2"),
            (manifest(requires={"annex": {ANNEX: TAG}}), "the release is 1.2"),
            (manifest(repo_id=""), "repo_id"),
            (manifest(commit=COMMIT[:39]), "commit"),
            (manifest(commit=COMMIT.upper()), "commit"),
            (b'{"name": "notes", "name": "notes"}', "held twice"),
        ]:
            with self.subTest(said):
                files = {"tehas-plugin.json": m}
                self.refused_check(self.write(package(root(files=files))), said)

    def test_one_repository_and_one_commit_for_the_package(self):
        other = {"tehas-plugin.json": manifest("rooms", repo_id="R_other")}
        self.refused_check(self.write(package(root(), root("rooms", files=other))), "repository")
        other = {"tehas-plugin.json": manifest("rooms", commit="f" * 40)}
        self.refused_check(self.write(package(root(), root("rooms", files=other))), "one commit")

    def test_the_caps(self):
        many = [(f"{TOP}/plugin/notes/dist/{i}", "f", b"") for i in range(annex_package.PLUGIN_ENTRIES_MAX)]
        self.refused_check(self.write(package(root()) + many), "entries under plugin/")

    def test_a_tag_that_is_not_the_tarballs_is_refused(self):
        self.refused_check(self.write(package(root())), "not named", tag="v1.2.1")


def elf(machine, bits=2, order=1):
    """The first bytes of an ELF program for MACHINE, as e_machine names it."""
    ident = b"\x7fELF" + bytes([bits, order, 1]) + b"\x00" * 9
    return ident + b"".join(n.to_bytes(2, "little" if order == 1 else "big") for n in (3, machine)) + b"\x00" * 44


class Machine(Case):
    """The program is for the architecture its tarball is named for."""

    ARM = f"{REPOSITORY}-{TAG}-linux-aarch64.tar.gz"
    # The program, the architecture it is named for, and what is said.
    WRONG = [(elf(62), "aarch64", "is for x86_64"), (elf(183), "x86_64", "is for aarch64"),
             (elf(243), "x86_64", "machine 243"), (elf(62, bits=1), "x86_64", "is for x86_64, 32-bit"),
             (elf(183, order=2), "aarch64", "is for aarch64, big-endian"), (elf(62)[:19], "x86_64", "ends inside"),
             (elf(62)[:4], "x86_64", "ends inside")]

    def test_a_program_for_another_machine_is_not_packed(self):
        for program, arch, said in self.WRONG:
            with self.subTest(said=said, arch=arch):
                with open(self.program, "wb") as f:
                    f.write(program)
                self.refused_pack(said, arch=arch)
                self.refused_pack(f"named for {arch}", arch=arch)

    def test_a_tarball_with_a_program_for_another_machine_is_refused(self):
        for program, arch, said in self.WRONG:
            with self.subTest(said=said, arch=arch):
                at = self.write(package(root(), program=program), name=self.ARM if arch == "aarch64" else TARBALL)
                self.refused_check(at, said)
                self.refused_check(at, f"named for {arch}")

    def test_a_program_for_its_machine_and_a_script_are_taken(self):
        for program, arch in ((elf(62), "x86_64"), (elf(183), "aarch64"), (b"#!/bin/sh\n", "aarch64"), (b"", "x86_64")):
            with self.subTest(arch=arch, program=program[:4]):
                with open(self.program, "wb") as f:
                    f.write(program)
                shutil.rmtree(self.out, ignore_errors=True)
                at = self.pack(arch=arch)
                annex_package.check(at, annex=ANNEX, repository=REPOSITORY, program_name=PROGRAM, tag=TAG)


class Programs(Case):
    """A package with more than one program lists them all in PROGRAMS at
    its top; a package with one has no such file. pack looks at the count
    and at the size of them all before it reads, and check(), run on the
    finished bytes at pack's end, looks again: without the early look the
    late one refuses with the same words, so breaking the early one alone
    turns no test red. Neither look may go."""

    MORE = {"template-ctl": b"#!/bin/sh\necho ctl\n", "a-node": b"#!/bin/sh\necho node\n"}

    def files(self, more=None):
        """MORE as files on the disk, by the name each gets under bin/."""
        made = {}
        for i, (name, data) in enumerate((self.MORE if more is None else more).items()):
            made[name] = os.path.join(self.tmp, f"built-{i}")
            with open(made[name], "wb") as f:
                f.write(data)
        return made

    def listed(self, programs, lines=None, extra=()):
        """The entries of a package that holds PROGRAMS, by name, with
        LINES as its PROGRAMS file, or the right one."""
        if lines is None:
            lines = "".join(f"{sha(programs[n])}  bin/{n}\n" for n in sorted(programs))
        held = [e for e in package(root()) if not e[0].startswith(f"{TOP}/bin/")]
        held += [(f"{TOP}/bin/{n}", 0o755, data) for n, data in programs.items()]
        return held + [(f"{TOP}/PROGRAMS", "f", lines.encode())] + list(extra)

    def test_several_programs_pack_and_check(self):
        at = self.pack(more=self.files())
        with tarfile.open(at) as t:
            names = t.getnames()
            self.assertEqual([n for n in names if n.startswith(f"{TOP}/bin/")],
                             [f"{TOP}/bin/{PROGRAM}", f"{TOP}/bin/a-node", f"{TOP}/bin/template-ctl"])
            for n in (PROGRAM, *self.MORE):
                self.assertEqual(t.getmember(f"{TOP}/bin/{n}").mode, 0o755)
            self.assertEqual(t.getmember(f"{TOP}/PROGRAMS").mode, 0o644)
            said = t.extractfile(f"{TOP}/PROGRAMS").read().decode()
        all_of_them = {PROGRAM: b"#!/bin/sh\necho template\n", **self.MORE}
        self.assertEqual(said, "".join(f"{sha(all_of_them[n])}  bin/{n}\n" for n in sorted(all_of_them)))
        self.assertEqual(self.check(at), self.check(self.pack(out=os.path.join(self.tmp, "one"))),
                         "what is vouched for names no program")

    def test_the_order_they_are_given_in_changes_nothing(self):
        files = self.files()
        with open(self.pack(more=files), "rb") as f:
            once = f.read()
        shutil.rmtree(self.out)
        with open(self.pack(more=dict(reversed(files.items()))), "rb") as f:
            self.assertEqual(f.read(), once)

    def test_one_program_packs_the_bytes_it_always_did(self):
        with gzip.open(self.pack(more={})) as f:
            self.assertEqual(sha(f.read()), ONE_PROGRAM)

    def test_the_main_program_is_one_of_them(self):
        at = self.write(self.listed(self.MORE))
        self.refused_check(at, f"holds no bin/{PROGRAM}")
        for name in self.MORE:
            self.assertEqual(self.check(at, program_name=name)["annex"], ANNEX)

    def test_a_list_that_does_not_fit_what_is_there_is_refused(self):
        both = {PROGRAM: b"one", "other": b"two"}
        line = {n: f"{sha(d)}  bin/{n}\n" for n, d in both.items()}
        in_order = "".join(line[n] for n in sorted(both))
        for lines, said in (
                (line[PROGRAM], "does not name bin/other"),
                (in_order + f"{sha(b'x')}  bin/zz\n", "names bin/zz, which is not there"),
                (in_order.replace(sha(b"two"), sha(b"x")), "bin/other is not the one"),
                ("".join(line[n] for n in sorted(both, reverse=True)), "sorted"),
                (line["other"] * 2 + line[PROGRAM], "sorted"),
                (in_order[:-1], "newline"), ("", "newline"),
                (in_order + "\n", "sha256sum"),
                (in_order.replace("  bin/", " *bin/"), "sha256sum"),
                (in_order.replace("  bin/", "  ./bin/"), "sha256sum"),
                (in_order.replace("\n", "\r\n"), "sha256sum"),
                (in_order.upper(), "sha256sum")):
            with self.subTest(said=said, lines=lines[-90:]):
                self.refused_check(self.write(self.listed(both, lines)), said)

    def test_a_list_beside_one_program_is_refused(self):
        self.refused_check(self.write(self.listed({PROGRAM: b"one"})), "one program")

    def test_a_list_that_is_a_folder_or_there_twice_is_refused(self):
        both = {PROGRAM: b"one", "other": b"two"}
        self.refused_check(self.write(self.listed(both, extra=[(f"{TOP}/PROGRAMS", "f", b"")])), "twice")
        held = [e for e in self.listed(both) if e[0] != f"{TOP}/PROGRAMS"]
        self.refused_check(self.write(held + [(f"{TOP}/PROGRAMS", "d", b"")]), "not a regular file")

    def test_what_is_no_program_under_bin_is_refused(self):
        both = {PROGRAM: b"one", "other": b"two"}
        for path, kind, data, said in (("bin/Other", "f", b"", "program name"), ("bin/plugin", "f", b"", "program name"),
                                       ("bin/a/b", "f", b"", "program name"), ("bin/.x", "f", b"", "program name"),
                                       ("bin/more/", "d", b"", "not a regular file"),
                                       ("bin/more", "l", "other", "not a regular file"),
                                       ("bin/other", "f", b"two", "more than one other")):
            with self.subTest(path=path, kind=kind):
                self.refused_check(self.write(self.listed(both, extra=[(f"{TOP}/{path}", kind, data)])), said)

    def test_every_program_is_0755_in_the_archive(self):
        both = {PROGRAM: b"one", "other": b"two"}
        for which in both:
            for mode in (0o644, 0o700, 0o777, 0o4755, 0o2755, 0o1755):
                with self.subTest(which=which, mode=oct(mode)):
                    entries = [(p, mode if p == f"{TOP}/bin/{which}" else kind, data)
                               for p, kind, data in self.listed(both)]
                    self.refused_check(self.write(entries), f"bin/{which} has mode {mode:04o}, not 0755")

    def test_a_built_programs_own_mode_is_not_packed(self):
        files = self.files()
        for at in (self.program, *files.values()):
            os.chmod(at, 0o4700)
        with tarfile.open(self.pack(more=files)) as t:
            for n in (PROGRAM, *files):
                self.assertEqual(t.getmember(f"{TOP}/bin/{n}").mode, 0o755)

    def test_every_program_is_for_the_machine(self):
        self.refused_pack("a-node is for aarch64", program_name="z", more=self.files({"a-node": elf(183)}))
        self.refused_pack("other is for aarch64", more=self.files({"other": elf(183)}))
        self.refused_pack("other is for x86_64", arch="aarch64", more=self.files({"other": elf(62)}))
        self.refused_check(self.write(self.listed({PROGRAM: elf(62), "other": elf(183)})), "other is for aarch64")

    def test_the_caps_hold_for_all_of_them_together(self):
        most = annex_package.PROGRAMS_MAX
        many = {PROGRAM: b"", **{f"p{i}": b"" for i in range(most)}}
        self.refused_pack(f"more than {most} programs", more=self.files({n: b"" for n in many if n != PROGRAM}))
        self.refused_check(self.write(self.listed(many)), f"more than {most} programs")
        del many["p0"]
        self.assertEqual(self.check(self.write(self.listed(many)))["annex"], ANNEX)
        with mock.patch.object(annex_package, "PROGRAM_MAX", 40):
            self.assertEqual(self.check(self.write(self.listed({PROGRAM: b"a" * 20, "other": b"b" * 20})))["tag"], TAG)
            self.refused_check(self.write(self.listed({PROGRAM: b"a" * 20, "other": b"b" * 21})), "more than the 40 bytes")
            shutil.rmtree(self.out)
            self.refused_pack("more than", more=self.files({"other": b"b" * 21}))

    def test_a_further_program_that_can_not_be_packed_is_refused(self):
        good = self.files()
        for name in ("plugin", "../x", "Ctl", ""):
            with self.subTest(name):
                self.refused_pack("program name", more={name: good["a-node"]})
        self.refused_pack("twice", more={PROGRAM: good["a-node"]})
        self.refused_pack("no program", more={"other": os.path.join(self.tmp, "missing")})
        link = os.path.join(self.tmp, "a-link")
        os.symlink(self.program, link)
        self.refused_pack("not a regular file", more={"other": link})

    def test_the_command_line_takes_each_with_its_name(self):
        files = self.files()
        ours = ["--annex", ANNEX, "--repository", REPOSITORY, "--program-name", PROGRAM, "--tag", TAG]
        pack = ["pack", "--root", self.tree, "--program", self.program, "--arch", "x86_64", "--repo-id", REPO_ID,
                "--commit", COMMIT, "--out", self.out, *ours]
        more = [x for n, at in files.items() for x in ("--with-program", f"{n}={at}")]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(annex_package.main(pack + more), 0, err.getvalue())
            self.assertEqual(annex_package.main(["check", os.path.join(self.out, TARBALL), *ours]), 0, err.getvalue())
        for bad, said in ((more + more[:2], "a second time"), (["--with-program", "other"], "NAME=FILE"),
                          (["--with-program", "=" + files["a-node"]], "NAME=FILE"), (["--with-program", "other="], "NAME=FILE")):
            with self.subTest(bad=bad[-2:]):
                err = io.StringIO()
                with self.assertRaises(SystemExit) as e, redirect_stderr(err):
                    annex_package.main(pack + bad)
                self.assertEqual(e.exception.code, 2)
                self.assertIn(said, err.getvalue())


class Main(Case):
    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = annex_package.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    def test_pack_then_check_from_the_command_line(self):
        rc, out, err = self.run_main("pack", "--root", self.tree, "--program", self.program,
                                     "--repository", REPOSITORY, "--program-name", PROGRAM,
                                     "--annex", ANNEX, "--tag", TAG,
                                     "--arch", "x86_64", "--repo-id", REPO_ID, "--commit", COMMIT,
                                     "--out", self.out)
        self.assertEqual(rc, 0, err)
        at = os.path.join(self.out, TARBALL)
        self.assertEqual(out.strip(), at)
        rc, out, err = self.run_main("check", at, "--annex", ANNEX, "--repository", REPOSITORY,
                                     "--program-name", PROGRAM, "--tag", TAG)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["annex_release"], "1.2")
        self.assertIn("minisign", err, "the signature step is named, and left to minisign")
        self.assertIn(f'"{REPOSITORY} {TAG} <file>"', err, "the trusted comment names the release")

    def test_an_option_given_twice_is_a_bad_command_line(self):
        ours = ["--annex", ANNEX, "--repository", REPOSITORY, "--program-name", PROGRAM, "--tag", TAG]
        pack = ["--root", self.tree, "--program", self.program, "--arch", "x86_64", "--repo-id", REPO_ID,
                "--commit", COMMIT, "--out", self.out]
        at = self.pack()
        for command, args in ((["pack"], ours + pack), (["check", at], ours + ["--key", at])):
            for i in range(0, len(args), 2):
                for again in (args[i:i + 2], [f"{args[i]}={args[i + 1]}"], [args[i], os.path.join(self.tmp, "other")]):
                    with self.subTest(command=command[0], again=again):
                        err = io.StringIO()
                        with self.assertRaises(SystemExit) as e, redirect_stderr(err):
                            annex_package.main(command + args + again)
                        self.assertEqual(e.exception.code, 2)
                        self.assertIn(f"{args[i]} is given twice", err.getvalue())

    def test_a_refusal_exits_1_and_names_why(self):
        at = self.write(package(root(files={"tehas-plugin.json": manifest(commit="x")})))
        rc, out, err = self.run_main("check", at, "--annex", ANNEX, "--repository", REPOSITORY,
                                     "--program-name", PROGRAM, "--tag", TAG)
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("commit", err)


# Raw tar bytes, written header by header, so a test can build what a
# tar library would never write.

USTAR, GNU, OLD = b"ustar\x0000", b"ustar  \x00", b"\x00" * 8


def header(name, typeflag=b"0", size=0, prefix=b"", magic=USTAR, signed=False, size_field=None,
           mode=b"0000644\x00"):
    h = bytearray(512)
    name = name if isinstance(name, bytes) else name.encode()
    h[0:len(name)] = name
    h[100:108] = mode
    h[108:116] = b"0000000\x00"
    h[116:124] = b"0000000\x00"
    h[124:136] = size_field if size_field is not None else f"{size:011o}\x00".encode()
    h[136:148] = b"00000000000\x00"
    h[156:157] = typeflag
    h[257:265] = magic
    h[345:345 + len(prefix)] = prefix
    h[148:156] = b" " * 8
    total = sum(b - 256 if signed and b > 127 else b for b in h)
    h[148:156] = f"{total:06o}\x00 ".encode()
    return bytes(h)


def member(name, data=b"", typeflag=b"0", **kw):
    kw.setdefault("size", len(data))
    return header(name, typeflag, **kw) + data + b"\x00" * (-len(data) % 512)


def pax(records, typeflag=b"x"):
    body = b""
    for k, v in records:
        line = f" {k}={v}\n".encode()
        n = len(line) + 1
        n = len(str(n + len(str(n)) - 1).encode()) + len(line)
        body += str(n).encode() + line
    return member("././@PaxHeader", body, typeflag)


def raw_entries(entries):
    out = b""
    for name, kind, data in entries:
        if kind == "d":
            out += member(name if name.endswith("/") else name + "/", typeflag=b"5")
        else:
            out += member(name, data)
    return out


def tar_of(*parts, end=b"\x00" * 1024):
    return b"".join(parts) + end


def gz(body):
    return gzip.compress(body, mtime=0)


class Raw(Case):
    """Each archive form the vouching party's reader refuses, or reads
    otherwise than a tar library does, is refused here too."""

    def good(self):
        return raw_entries(package(root()))

    def test_a_raw_package_holds(self):
        self.check(self.write(gz(tar_of(self.good()))))

    def test_a_mode_field_readers_take_apart_is_refused_with_several_programs(self):
        two = {PROGRAM: b"one", "other": b"two"}
        lines = "".join(f"{sha(two[n])}  bin/{n}\n" for n in sorted(two)).encode()
        rest = raw_entries([e for e in package(root()) if not e[0].startswith(f"{TOP}/bin/")])
        one = member(f"{TOP}/bin/{PROGRAM}", b"one", mode=b"0000755\x00")

        def at(mode):
            return self.write(gz(tar_of(rest, member(f"{TOP}/PROGRAMS", lines), one,
                                        member(f"{TOP}/bin/other", b"two", mode=mode))))
        self.check(at(b"0000755\x00"))
        self.check(at(b"   755 \x00"))
        for mode in (b"\x00\x000755\x00\x00", b"\x00" * 5 + b"755", b" \x00 755 \x00", b"\x80" + b"\x00" * 5 + b"\x01\xed",
                     b"\x00" * 8, b"0000955\x00"):
            with self.subTest(mode):
                self.refused_check(at(mode), "the mode field")

    def test_one_program_is_judged_as_it_was(self):
        """What std5 took before a package could hold more: no reader takes
        a mode from the archive, and bin may be there with a slash and
        without."""
        rest = raw_entries([e for e in package(root()) if not e[0].startswith(f"{TOP}/bin/")])
        for mode in (b"0000644\x00", b"0004755\x00", b"\x00" * 8, b"0000955\x00"):
            with self.subTest(mode):
                self.check(self.write(gz(tar_of(rest, member(f"{TOP}/bin/{PROGRAM}", b"one", mode=mode)))))
        twice = member(f"{TOP}/bin/", typeflag=b"5") + member(f"{TOP}/bin", typeflag=b"5")
        self.check(self.write(gz(tar_of(rest, twice, member(f"{TOP}/bin/{PROGRAM}", b"one")))))
        self.refused_check(self.write(gz(tar_of(rest, member(f"{TOP}/bin/", typeflag=b"5") * 2,
                                               member(f"{TOP}/bin/{PROGRAM}", b"one")))), "twice")

    def test_a_gnu_tarball_with_a_long_name_holds(self):
        rel = "dist/" + "a" * 120 + ".js"
        long = f"{TOP}/plugin/notes/{rel}"
        files = {"tehas-plugin.json": manifest(), rel: b"x"}
        index = "".join(f"{sha(files[p])}  {p}\n" for p in sorted(files, key=str.encode)).encode()
        body = member(f"{TOP}/VERSION", (TAG + "\n").encode(), magic=GNU)
        body += member(f"{TOP}/COMMIT", (COMMIT + "\n").encode(), magic=GNU)
        body += member(f"{TOP}/LICENSE", b"Apache-2.0\n", magic=GNU)
        body += member(f"{TOP}/bin/{PROGRAM}", b"#!/bin/sh\n", magic=GNU)
        body += member(f"{TOP}/plugin/", typeflag=b"5", magic=GNU)
        body += member(f"{TOP}/plugin/notes/", typeflag=b"5", magic=GNU)
        body += member("././@LongLink", long.encode() + b"\x00", b"L", magic=GNU)
        body += member(f"{TOP}/plugin/notes/dist/" + "a" * 48, b"x", magic=GNU)
        body += member(f"{TOP}/plugin/notes/tehas-plugin.json", files["tehas-plugin.json"], magic=GNU)
        body += member(f"{TOP}/plugin/notes/" + annex_package.INDEX, index, magic=GNU)
        self.check(self.write(gz(tar_of(body))))

    def test_a_ustar_prefix_is_joined(self):
        index_line = f"{sha(b'x')}  dist/x.js\n"
        files = {"tehas-plugin.json": manifest()}
        index = (index_line + f"{sha(files['tehas-plugin.json'])}  tehas-plugin.json\n").encode()
        body = raw_entries(package([("plugin/notes/", "d", b"")]))
        body += member("x.js", b"x", prefix=f"{TOP}/plugin/notes/dist".encode())
        body += member(f"{TOP}/plugin/notes/tehas-plugin.json", files["tehas-plugin.json"])
        body += member(f"{TOP}/plugin/notes/" + annex_package.INDEX, index)
        self.check(self.write(gz(tar_of(body))))

    def refused_raw(self, body, said, **kw):
        self.refused_check(self.write(gz(tar_of(body, **kw) if not isinstance(body, tuple) else body[0])), said)

    def test_the_entry_types(self):
        for typeflag, said in [(b"g", "type g"), (b"S", "type S"), (b"K", "type K"), (b"7", "type 7"),
                               (b"1", "type 1"), (b"2", "type 2"), (b"3", "type 3"), (b"6", "type 6")]:
            with self.subTest(typeflag):
                self.refused_raw(self.good() + member(f"{TOP}/plugin/notes/dist/y", typeflag=typeflag), said)

    def test_a_pax_global_header_is_refused(self):
        self.refused_raw(pax([("comment", "x")], b"g") + self.good(), "type g")

    def test_gnu_sparse_keys_in_pax_are_refused(self):
        body = pax([("GNU.sparse.name", "plugin/notes/dist/a.js"), ("GNU.sparse.map", "10,6")])
        self.refused_raw(self.good() + body + member(f"{TOP}/plugin/notes/dist/b", b"STORED"), "GNU.sparse.name")

    def test_a_long_name_beside_a_pax_path_is_refused(self):
        body = pax([("path", "plugin/notes/dist/a.js")])
        body += member("././@LongLink", b"plugin/notes/dist/b.js\x00", b"L", magic=GNU)
        body += member("short", b"x")
        self.refused_raw(self.good() + body, "two names")

    def test_two_extension_headers_of_one_kind_are_refused(self):
        body = pax([("path", "plugin/notes/dist/a")]) + pax([("path", "plugin/notes/dist/b")]) + member("x", b"")
        self.refused_raw(self.good() + body, "two pax headers")
        long = member("././@LongLink", b"plugin/notes/dist/a\x00", b"L", magic=GNU)
        self.refused_raw(self.good() + long + long + member("x", b"", magic=GNU), "two long names")

    def test_an_extension_header_with_no_member_is_refused(self):
        self.refused_raw(self.good() + pax([("path", "plugin/notes/dist/a")]), "no member")

    def test_a_pax_key_outside_the_list_is_refused(self):
        self.refused_raw(self.good() + pax([("linkpath", "x")]) + member("plugin/notes/dist/a"), "linkpath")
        self.refused_raw(self.good() + pax([("path", "plugin/notes/dist/a"), ("path", "plugin/notes/dist/b")])
                         + member("x"), "twice")

    def program_with_pax(self, records, header_size, data):
        """The program entry behind a pax header whose size the vouching
        party may read otherwise; the rest a good package."""
        body = records + header(f"{TOP}/bin/{PROGRAM}", size=header_size) + data + b"\x00" * (-len(data) % 512)
        return body + raw_entries([("plugin/", "d", b"")] + root())

    def test_a_newline_in_a_pax_value_is_refused(self):
        # The vouching party's reader splits pax data at every newline, so a
        # value holding one hides a later size or path from it.
        data = b"#!/bin/sh\n" + b"x" * 90
        body = self.program_with_pax(pax([("uname", "a\nb"), ("size", str(len(data)))]), 0, data)
        self.refused_raw(body, "newline")
        path = pax([("path", "plugin/notes/dist/x\ny")]) + member("plugin/notes/src/", typeflag=b"5")
        self.refused_raw(self.good() + path, "newline")

    def test_an_empty_line_in_a_pax_header_is_refused(self):
        body = pax([("uname", "x\n"), ("path", "plugin/notes/dist/view/index.html")]) + member("evil", b"x")
        self.refused_raw(self.good() + body, "newline")
        raw = b"11 uname=x\n\n"
        self.refused_raw(self.good() + member("././@PaxHeader", raw, b"x") + member("plugin/notes/dist/a"),
                         "pax record")

    def test_a_pax_header_not_ending_in_a_newline_is_refused(self):
        self.refused_raw(self.good() + member("././@PaxHeader", b"11 uname=x", b"x") + member("plugin/notes/dist/a"),
                         "pax record")

    def test_a_pax_length_the_crate_reads_otherwise_is_refused(self):
        self.refused_raw(self.good() + member("././@PaxHeader", b"+11 uname=x\n", b"x")
                         + member("plugin/notes/dist/a"), "pax record")

    def test_numbers_too_long_are_named_refusals(self):
        big = member("././@PaxHeader", b"9" * 5000 + b" uname=x\n", b"x") + member("plugin/notes/dist/a")
        self.refused_raw(self.good() + big, "pax record")
        body = pax([("size", "1" * 5000)]) + member("plugin/notes/dist/a")
        self.refused_raw(self.good() + body, "size")
        body = pax([("size", "99999999999999999999")]) + member("plugin/notes/dist/a")
        self.refused_raw(self.good() + body, "size")

    def test_a_malformed_pax_record_is_refused(self):
        bad = member("././@PaxHeader", b"99 path=x\n", b"x")
        self.refused_raw(self.good() + bad + member("plugin/notes/dist/a"), "pax record")
        bad = pax([("size", "x1")]) + member("plugin/notes/dist/a")
        self.refused_raw(self.good() + bad, "size")

    def test_a_nul_type_entry_ending_in_a_slash_is_refused(self):
        self.refused_raw(self.good() + member(f"{TOP}/plugin/notes/dist/extra/", typeflag=b"\x00"),
                         "only a folder")

    def test_an_empty_path_part_is_refused(self):
        self.refused_raw(self.good() + member(f"{TOP}/plugin/notes/dist/more//", typeflag=b"5"), "plain path")

    def test_a_folder_plugin_with_no_slash_is_refused(self):
        body = member(f"{TOP}/bin/{PROGRAM}", b"#!/bin/sh\n") + member(f"{TOP}/plugin", typeflag=b"5")
        self.refused_raw(body, "may hold")

    def test_a_gnu_header_with_bytes_in_the_prefix_is_refused(self):
        self.refused_raw(self.good() + member("notes.js", b"x", prefix=b"plugin/notes/dist/view", magic=GNU),
                         "prefix")

    def test_an_old_header_is_refused(self):
        self.refused_raw(self.good() + member("plugin/notes/dist/a", b"x", magic=OLD), "ustar")

    def test_a_signed_checksum_is_refused(self):
        self.refused_raw(self.good() + member("plugin/notes/dist/\u00e9.js".encode(), b"", signed=True),
                         "checksum")

    def test_a_size_in_base_256_is_refused(self):
        self.refused_raw(self.good() + member("plugin/notes/dist/a", size_field=b"\x80" + b"\x00" * 11),
                         "size")

    def test_a_folder_that_holds_bytes_is_refused(self):
        self.refused_raw(self.good() + header(f"{TOP}/plugin/notes/dist/z/", b"5", size=512) + b"\x00" * 512,
                         "holds bytes")

    def test_a_path_not_in_utf8_is_refused(self):
        self.refused_raw(self.good() + member((TOP + "/plugin/notes/dist/").encode() + b"\xff.js", b""),
                         "UTF-8")

    def test_the_end_of_the_archive(self):
        self.refused_raw(self.good(), "end of archive", end=b"")
        self.refused_raw(self.good() + header("plugin/notes/dist/a", size=10), "ends inside", end=b"")
        self.refused_raw(self.good(), "after the end", end=b"\x00" * 1024 + b"x")

    def test_the_padding_is_measured_after_the_first_zero_block(self):
        cap = annex_package.PADDING_MAX
        self.check(self.write(gz(tar_of(self.good(), end=b"\x00" * (512 + cap)))))
        self.refused_raw(self.good(), "padding", end=b"\x00" * (512 + cap + 1))

    def test_the_bytes_are_hashed_as_stored(self):
        # A pax size overrides the header's, as the vouching party reads it.
        files = {"tehas-plugin.json": manifest(), "dist/a": b"AB"}
        index = "".join(f"{sha(files[p])}  {p}\n" for p in sorted(files, key=str.encode)).encode()
        body = raw_entries(package([("plugin/notes/", "d", b"")]))
        body += pax([("size", "2")]) + header(f"{TOP}/plugin/notes/dist/a", size=1) + b"AB" + b"\x00" * 510
        body += member(f"{TOP}/plugin/notes/tehas-plugin.json", files["tehas-plugin.json"])
        body += member(f"{TOP}/plugin/notes/" + annex_package.INDEX, index)
        self.check(self.write(gz(tar_of(body))))


class Caps(Case):
    def capped(self, name, value):
        old = getattr(annex_package, name)
        setattr(annex_package, name, value)
        self.addCleanup(setattr, annex_package, name, old)

    def test_the_program_cap(self):
        self.capped("PROGRAM_MAX", 4)
        self.refused_check(self.write(package(root())), "bytes a program may be")

    def test_the_plugin_bytes_cap(self):
        self.capped("PLUGIN_BYTES_MAX", 10)
        self.refused_check(self.write(package(root())), "bytes under plugin/")

    def test_the_unpacked_cap(self):
        self.capped("UNPACKED_MAX", 2048)
        self.refused_check(self.write(package(root())), "unpacks to more than")

    def test_the_compressed_cap(self):
        self.capped("COMPRESSED_MAX", 64)
        self.refused_check(self.write(package(root())), "more than 64 bytes")

    def test_the_sum_file_cap_and_kind(self):
        at = self.write(package(root()))
        with open(at + ".sha256", "a", encoding="utf-8") as f:
            f.write("x" * 4096)
        self.refused_check(at, ".sha256")
        os.remove(at + ".sha256")
        os.mkfifo(at + ".sha256")
        self.refused_check(at, "not a regular file")

    def test_a_tarball_that_is_not_a_regular_file_is_refused(self):
        os.makedirs(os.path.join(self.out, TARBALL))
        self.refused_check(os.path.join(self.out, TARBALL), "not a regular file")


class Json(Case):
    def test_what_the_vouching_partys_json_reader_refuses(self):
        good = manifest()
        for data, said in [(b"\xef\xbb\xbf" + good, "UTF-8"), (good.decode().encode("utf-16"), "UTF-8"),
                           (good[:-2] + b', "x": NaN}\n', "NaN"), (good[:-2] + b', "x": Infinity}\n', "Infinity"),
                           (good[:-2] + b', "x": -Infinity}\n', "Infinity"),
                           (good[:-2] + b', "x": "\\ud800"}\n', "surrogate"), (b"\xff" + good, "UTF-8")]:
            with self.subTest(said):
                self.refused_check(self.write(package(root(files={"tehas-plugin.json": data}))), said)

    def test_skills_null_is_no_skills(self):
        files = {"tehas-plugin.json": manifest(skills=None)}
        self.check(self.write(package(root(files=files))))

    def test_the_key_line_is_trimmed_as_the_vouching_party_trims_it(self):
        raw = b"Ed" + bytes(40)
        line = base64.b64encode(raw).decode()
        self.assertEqual(annex_package.key_sha256(f"c\n\u3000{line}\u2028\n"), sha(raw))
        for odd in ("\x1c", "\x1f"):
            with self.subTest(repr(odd)):
                with self.assertRaises(annex_package.Refused):
                    annex_package.key_sha256(f"c\n{line}{odd}\n")

    def test_a_key_line_not_in_ascii_is_a_named_refusal(self):
        line = base64.b64encode(b"Ed" + bytes(40)).decode()
        with self.assertRaises(annex_package.Refused):
            annex_package.key_sha256(f"c\n{line[:10]}\u00e9{line[10:]}\n")

    def test_a_manifest_nested_too_deep_is_refused(self):
        deep = manifest()[:-2] + b', "deep": ' + b"[" * 1500 + b"]" * 1500 + b"}\n"
        self.refused_check(self.write(package(root(files={"tehas-plugin.json": deep}))), "deep")

    def test_the_key_lines_are_split_as_the_vouching_party_splits_them(self):
        raw = b"Ed" + bytes(40)
        key = f"untrusted comment: a\x0cb\x85c\n{base64.b64encode(raw).decode()}\r\n"
        self.assertEqual(annex_package.key_sha256(key), sha(raw))


if __name__ == "__main__":
    unittest.main()
