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

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import annex_package  # noqa: E402

TEMPLATE = os.path.join(HERE, "testdata", "annex-template")
ANNEX, PROGRAM, TAG = "template", "tehas-template", "v1.2.0-rc.3"
REPO_ID, COMMIT = "R_kgDOTemplate", "0123456789abcdef0123456789abcdef01234567"
TARBALL = f"{PROGRAM}-{TAG}-linux-x86_64.tar.gz"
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
    'd' a folder, 'l' a symbolic link to data. Owners 0, time 0."""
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
                info.size, info.mode = len(data), 0o644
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
    entries = [(PROGRAM, "f", program), ("plugin/", "d", b"")]
    for r in roots:
        entries += r
    return entries


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.tree = os.path.join(self.tmp, "tree")
        shutil.copytree(TEMPLATE, self.tree)
        build(self.tree)
        self.program = os.path.join(self.tmp, "program")
        with open(self.program, "wb") as f:
            f.write(b"#!/bin/sh\necho template\n")
        self.out = os.path.join(self.tmp, "out")

    def pack(self, **over):
        args = dict(root=self.tree, program=self.program, program_name=PROGRAM, annex=ANNEX,
                    tag=TAG, arch="x86_64", repo_id=REPO_ID, commit=COMMIT, out=self.out)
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
        args = dict(annex=ANNEX, program_name=PROGRAM, tag=TAG)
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
            self.assertEqual(names[0], PROGRAM, "the program comes first")
            want = ["plugin", "plugin/notes", "plugin/notes/dist", "plugin/notes/dist/view",
                    "plugin/notes/skills", "plugin/notes/skills/notes"]
            want += [f"plugin/notes/{p}" for p in PACKED + [annex_package.INDEX]]
            self.assertEqual(sorted(names[1:]), sorted(want))
            self.assertFalse([n for n in names if "/src" in n or "prototype" in n],
                             "source and the prototype stay in the repository")
            for m in members:
                self.assertEqual((m.uid, m.gid, m.mtime), (0, 0, 0), m.name)
            self.assertEqual(t.getmember(PROGRAM).mode, 0o755)
            files = {m.name: t.extractfile(m).read() for m in members if m.isreg()}
        packed = json.loads(files["plugin/notes/tehas-plugin.json"])
        self.assertEqual(packed["requires"], {"annex": {ANNEX: "1.2"}})
        self.assertEqual((packed["repo_id"], packed["commit"]), (REPO_ID, COMMIT))
        with open(os.path.join(TEMPLATE, "plugin/notes/tehas-plugin.json"), encoding="utf-8") as f:
            source = json.load(f)
        self.assertEqual({k: v for k, v in packed.items() if k not in ("requires", "repo_id", "commit")},
                         source, "the claim is all the pack adds to the manifest")
        index = files[f"plugin/notes/{annex_package.INDEX}"]
        self.assertEqual(index.decode(), "".join(f"{sha(files['plugin/notes/' + p])}  {p}\n" for p in PACKED))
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
        said = annex_package.check(self.pack(), annex=ANNEX, program_name=PROGRAM, tag=TAG, key=key)
        self.assertEqual(list(said), ["annex", "tag", "annex_release", "key_sha256", "plugins"],
                         "the fields in the vouching party's order")
        self.assertEqual(said["key_sha256"], sha(raw))

    def test_an_annex_with_no_plugin_folder_packs_the_program_alone(self):
        shutil.rmtree(os.path.join(self.tree, "plugin"))
        at = self.pack()
        with tarfile.open(at) as t:
            self.assertEqual(t.getnames(), [PROGRAM])
        self.assertEqual(self.check(at)["plugins"], [])

    def test_the_aarch64_pack_is_named_for_it(self):
        at = self.pack(arch="aarch64")
        self.assertEqual(os.path.basename(at), f"{PROGRAM}-{TAG}-linux-aarch64.tar.gz")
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
        self.refused_pack("no program", program=os.path.join(self.tmp, "missing"))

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

    def test_node_modules_prototype_and_tests_in_dist_are_left_out(self):
        dist = os.path.join(self.tree, "plugin/notes/dist")
        for folder in ["node_modules/x", "prototype", "view/tests"]:
            os.makedirs(os.path.join(dist, folder))
            with open(os.path.join(dist, folder, "a.js"), "w", encoding="utf-8") as f:
                f.write("x\n")
        with tarfile.open(self.pack()) as t:
            names = t.getnames()
        self.assertFalse([n for n in names if "node_modules" in n or "prototype" in n or "tests" in n], names)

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
            (package(root()) + [("plugin/notes/dist/x", "l", "/etc/passwd")], "not a regular file or a folder"),
            (package(root()) + [("plugin/notes/dist/../x", "f", b"")], "plain path"),
            (package(root()) + [("plugin/notes/dist//x", "f", b"")], "plain path"),
            (package(root()) + [("plugin/notes/dist\\x", "f", b"")], "plain path"),
            (package(root()) + [("plugin/notes/dist/view/index.html", "f", b"")], "twice"),
            (package(root()) + [("README", "f", b"")], "besides"),
            ([("plugin/", "d", b"")] + root(), "holds no"),
            (package(root()) + [(PROGRAM, "f", b"")], "more than"),
            ([(PROGRAM, "l", "/bin/sh")], "not a regular file"),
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
            ({"tehas-plugin.json": manifest(skills=["notes"])}, "skills/"),
        ]:
            with self.subTest(said):
                self.refused_check(self.write(package(root(files=files))), said)

    def test_a_folder_without_a_manifest_or_named_otherwise(self):
        self.refused_check(self.write(package([("plugin/empty/", "d", b"")])), "holds no tehas-plugin.json")
        self.refused_check(self.write(package(root(folder="other"))), "plugin/<name>")
        self.refused_check(self.write(package(root(folder="Notes", name="Notes"))), "plugin name")
        self.refused_check(self.write(package() + [("plugin/x.json", "f", b"")]), "directly under plugin/")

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
        many = [(f"plugin/notes/dist/{i}", "f", b"") for i in range(annex_package.PLUGIN_ENTRIES_MAX)]
        self.refused_check(self.write(package(root()) + many), "entries under plugin/")

    def test_a_tag_that_is_not_the_tarballs_is_refused(self):
        self.refused_check(self.write(package(root())), "not named", tag="v1.2.1")


class Main(Case):
    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = annex_package.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    def test_pack_then_check_from_the_command_line(self):
        rc, out, err = self.run_main("pack", "--root", self.tree, "--program", self.program,
                                     "--program-name", PROGRAM, "--annex", ANNEX, "--tag", TAG,
                                     "--arch", "x86_64", "--repo-id", REPO_ID, "--commit", COMMIT,
                                     "--out", self.out)
        self.assertEqual(rc, 0, err)
        at = os.path.join(self.out, TARBALL)
        self.assertEqual(out.strip(), at)
        rc, out, err = self.run_main("check", at, "--annex", ANNEX, "--program-name", PROGRAM, "--tag", TAG)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["annex_release"], "1.2")
        self.assertIn("minisign", err, "the signature step is named, and left to minisign")

    def test_a_refusal_exits_1_and_names_why(self):
        at = self.write(package(root(files={"tehas-plugin.json": manifest(commit="x")})))
        rc, out, err = self.run_main("check", at, "--annex", ANNEX, "--program-name", PROGRAM, "--tag", TAG)
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("commit", err)


if __name__ == "__main__":
    unittest.main()
