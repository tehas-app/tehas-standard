#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Tests of tools/dot_tehas.py, on throwaway git repositories: a standard
and a repository that follows it. No network. Run:
python3 -I -m unittest discover -s tools -p '*_test.py'"""

import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dot_tehas  # noqa: E402

URL = dot_tehas.STANDARD_URL

# git sets these for a hook, and they win over `-C` and the working
# directory: what is made here would land in the repository they name.
for name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[name]

LIBRARY = '''version = 1
profile = "rust"

[[check]]
id = "routes"
rule = "R1"
what = "routes are written only in the adapter"
pattern = '{pattern}'
comment = "//"
'''

CONFIG = '''# The checks.

version = 1

[[check]]
id = "routes"
rule = "R1"
what = "routes only in the adapter, as this repository said it"
# the API's prefix
pattern = '{pattern}'
files = ["src/**/*.rs"]
allowed = ["src/adapter.rs"]
comment = "//"
max = 1
why = "the page, until step 4"

[[check]]
id = "own"
rule = "R4"
what = "no Value in a signature"
pattern = '\\bValue\\b'
files = ["src/**/*.rs"]
max = 1
why = "the page's handler"
'''

WORKFLOW = '''name: architecture
on: pull_request
jobs:
  architecture:
    runs-on: ubuntu-latest
    steps:
      - run: python3 -I scripts/architecture_test.py
      - run: python3 -I scripts/architecture.py --config architecture.toml
'''

AGENTS = '''# Agents

This repository follows tehas-standard v2 (`tehas.toml`):
https://github.com/tehas-app/tehas-standard/tree/v2/v2

The counts are in `architecture.toml`; see also tehas-standard v2 below.
'''


def sh(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


class Git:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        unittest.addModuleCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        sh("git", "init", "-q", "-b", "main", cwd=self.root)
        sh("git", "config", "user.email", "test@example.invalid", cwd=self.root)
        sh("git", "config", "user.name", "test", cwd=self.root)

    def write(self, path, data):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode())
        sh("git", "add", path, cwd=self.root)

    def read(self, path):
        with open(os.path.join(self.root, path), "rb") as f:
            return f.read()

    def exists(self, path):
        return os.path.exists(os.path.join(self.root, path))

    def commit(self, tag=None):
        sh("git", "commit", "-q", "-m", "x", cwd=self.root)
        if tag:
            sh("git", "tag", tag, cwd=self.root)

    def tree(self):
        return subprocess.run(["git", "write-tree"], cwd=self.root, capture_output=True, text=True).stdout.strip()


def real(name):
    with open(os.path.join(HERE, name), "rb") as f:
        return f.read()


def standard(pattern="/api/", tag="v2.1"):
    s = Git()
    s.write("v2.1/coding.md", "# Coding standard v2.1\n")
    s.write("v2.1/checks/rust.toml", LIBRARY.format(pattern=pattern))
    for name in ("architecture.py", "architecture_test.py", "api_changes.py", "api_changes_test.py"):
        s.write(f"tools/{name}", real(name))
    s.commit(tag)
    return s


def repository(pattern="/api/", extra=None):
    r = Git()
    r.write("tehas.toml", f'# The pointer.\n[standard]\nurl = "{URL}"\nversion = "v2"\n\n[platform]\nrust = "1.x"\n')
    r.write("architecture.toml", CONFIG.format(pattern=pattern))
    r.write("scripts/architecture.py", real("architecture.py"))
    r.write("scripts/architecture_test.py", b"# the repository's old copy\n")
    r.write("scripts/api_changes.py", b"# copied, but not run here\n")
    r.write(".github/workflows/architecture.yml", WORKFLOW)
    r.write("AGENTS.md", AGENTS)
    r.write("CHANGELOG.md", "- architecture.toml gained a check\n")
    r.write("src/adapter.rs", 'fn get() { call("/api/a") }\n')
    r.write("src/web.rs", 'fn page(v: Value) {\n  call("/api/c")\n}\n')
    for path, text in (extra or {}).items():
        r.write(path, text)
    r.commit()
    return r


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = dot_tehas.main(list(args))
    return code, out.getvalue() + err.getvalue()


def migrate(r, s, *more):
    return run("migrate", "--version", "v2.1", "--root", r.root, "--from", s.root, "--no-run", *more)


def architecture(r):
    p = subprocess.run([sys.executable, "-I", "scripts/architecture.py", "--force"], cwd=r.root,
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


class Migrate(unittest.TestCase):
    def test_it_moves_splits_pins_vendors_and_rewrites(self):
        s, r = standard(), repository()
        code, out = migrate(r, s)
        self.assertEqual(code, 0, out)
        self.assertFalse(r.exists("tehas.toml") or r.exists("architecture.toml"))
        config = tomllib.loads(r.read(".tehas/architecture.toml").decode())
        routes, own = config["check"]
        self.assertEqual(sorted(routes), ["allowed", "files", "id", "max", "why"])
        self.assertIn("pattern", own)
        self.assertIn(b"# The checks.", r.read(".tehas/architecture.toml"))
        self.assertEqual(r.read(".tehas/checks/rust.toml"), s.read("v2.1/checks/rust.toml"))
        self.assertEqual(r.read("scripts/architecture_test.py"), real("architecture_test.py"))
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"]["version"], "v2.1")
        self.assertEqual(pointer["platform"], {"rust": "1.x"})
        self.assertEqual(pointer["checks"]["profiles"], ["rust"])
        self.assertEqual(pointer["sha256"], {
            p: hashlib.sha256(r.read(p)).hexdigest()
            for p in (".tehas/checks/rust.toml", "scripts/architecture.py", "scripts/architecture_test.py")})
        agents = r.read("AGENTS.md").decode()
        self.assertIn("tehas-standard v2.1 (`.tehas/tehas.toml`)", agents)
        self.assertIn("tree/v2.1/v2.1", agents)
        self.assertIn("in `.tehas/architecture.toml`; see also tehas-standard v2 below", agents)
        self.assertIn("--config .tehas/architecture.toml", r.read(".github/workflows/architecture.yml").decode())
        code, out = architecture(r)
        self.assertEqual(code, 0, out)
        self.assertIn("| `routes` | R1 |  | 1 | 1 | holds |", out)

    def test_the_move_keeps_history_and_stages_everything(self):
        s, r = standard(), repository()
        migrate(r, s)
        status = subprocess.run(["git", "status", "--porcelain"], cwd=r.root, capture_output=True, text=True).stdout
        self.assertIn("R  architecture.toml -> .tehas/architecture.toml", status)
        self.assertNotIn("??", status)
        self.assertNotRegex(status, r"(?m)^.M")

    def test_scripts_the_repository_does_not_run_and_other_files_stay(self):
        s, r = standard(), repository()
        migrate(r, s)
        self.assertEqual(r.read("scripts/api_changes.py"), b"# copied, but not run here\n")
        self.assertNotIn("api_changes", r.read(".tehas/tehas.toml").decode())
        self.assertEqual(r.read("CHANGELOG.md"), b"- architecture.toml gained a check\n")

    def test_the_output_is_deterministic(self):
        s = standard()
        a, b = repository(), repository()
        migrate(a, s)
        migrate(b, s)
        self.assertEqual(a.tree(), b.tree())

    def test_a_library_id_with_another_definition_stops_the_run_and_writes_nothing(self):
        s, r = standard(), repository(pattern="/v1/")
        before = r.tree()
        code, out = migrate(r, s)
        self.assertEqual(code, 2, out)
        self.assertIn("check routes: the library defines it, and pattern differ", out)
        self.assertEqual(r.tree(), before)
        self.assertTrue(r.exists("architecture.toml"))

    def test_a_repository_that_uses_no_library_vendors_none(self):
        s = standard()
        r = repository()
        r.write("architecture.toml", CONFIG.format(pattern="/api/").replace('id = "routes"', 'id = "mine"'))
        r.commit()
        code, out = migrate(r, s)
        self.assertEqual(code, 0, out)
        self.assertFalse(r.exists(".tehas/checks/rust.toml"))
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["checks"]["profiles"], [])
        self.assertEqual(sorted(pointer["sha256"]), ["scripts/architecture.py", "scripts/architecture_test.py"])
        code, out = architecture(r)
        self.assertEqual(code, 0, out)

    def test_a_moved_repository_is_refused(self):
        s, r = standard(), repository()
        migrate(r, s)
        r.commit()
        code, out = migrate(r, s)
        self.assertEqual(code, 2, out)
        self.assertIn(".tehas/tehas.toml is here already; take a version with `sync`", out)

    def test_a_ref_that_is_not_there_is_refused(self):
        s, r = standard(), repository()
        code, out = run("migrate", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("git fetch", out)

    def test_a_version_the_standard_lacks_is_refused(self):
        s, r = standard(tag="v2.2"), repository()
        code, out = run("migrate", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("has no v2.2/", out)

    def test_a_tag_named_by_its_date_is_fetched_by_ref(self):
        # a version's tag is its tag date, not its name: VERSION names the
        # directory and the pointer, --ref names the tag to fetch.
        s, r = standard(tag="2026-12-03"), repository()
        code, out = run("migrate", "--version", "v2.1", "--root", r.root, "--from", s.root,
                        "--ref", "refs/tags/2026-12-03", "--no-run")
        self.assertEqual(code, 0, out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"]["version"], "v2.1")


class Sync(unittest.TestCase):
    def moved(self):
        s, r = standard(), repository()
        migrate(r, s)
        r.commit()
        return s, r

    def test_it_copies_the_pinned_files_and_rewrites_version_and_hashes(self):
        s, r = self.moved()
        s.write("v2.2/coding.md", "# Coding standard v2.2\n")
        s.write("v2.2/checks/rust.toml", LIBRARY.format(pattern="/api/|Value"))
        s.commit("v2.2")
        code, out = run("sync", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertEqual(r.read(".tehas/checks/rust.toml"), s.read("v2.2/checks/rust.toml"))
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"]["version"], "v2.2")
        self.assertEqual(pointer["sha256"][".tehas/checks/rust.toml"],
                         hashlib.sha256(s.read("v2.2/checks/rust.toml")).hexdigest())
        self.assertEqual(r.read(".tehas/tehas.toml").decode().count("[checks]"), 1)
        # the wider pattern moves the count: the upgrade rule's re-measure
        code, out = architecture(r)
        self.assertEqual(code, 1, out)
        self.assertIn("routes (R1): 2 places, 1 allowed", out)

    def test_sync_to_the_same_version_changes_nothing(self):
        s, r = self.moved()
        before = r.tree()
        code, out = run("sync", "--version", "v2.1", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertEqual(r.tree(), before)

    def test_a_pin_this_tool_does_not_vendor_is_refused(self):
        s, r = self.moved()
        text = r.read(".tehas/tehas.toml").decode() + '"scripts/verify.sh" = "' + "0" * 64 + '"\n'
        r.write(".tehas/tehas.toml", text)
        code, out = run("sync", "--version", "v2.1", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("scripts/verify.sh: pinned, and not a file this tool vendors", out)

    def test_an_unmoved_repository_is_refused(self):
        s, r = standard(), repository()
        code, out = run("sync", "--version", "v2.1", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("move the repository with `migrate` first", out)

    def test_the_run_ends_with_the_architecture_scripts_code(self):
        s, r = self.moved()
        code, out = run("sync", "--version", "v2.1", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)


class Review(unittest.TestCase):
    """The review of #46: the read-back, ids, line endings, the config's
    values after the read-back."""

    def test_a_split_the_text_edit_cannot_make_is_refused(self):
        multi = "pattern = \'\'\'/api/\nx = 1\'\'\'"
        s = standard()
        s.write("v2.1/checks/rust.toml", LIBRARY.format(pattern="/api/").replace("pattern = '/api/'", multi))
        s.commit("v2.1x")
        r = repository()
        r.write("architecture.toml", CONFIG.format(pattern="/api/").replace("pattern = '/api/'", multi))
        r.commit()
        before = r.tree()
        code, out = run("migrate", "--version", "v2.1", "--root", r.root, "--from", s.root, "--ref", "refs/tags/v2.1x", "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("split it by hand", out)
        self.assertEqual(r.tree(), before)

    def test_a_check_with_no_id_is_refused_without_a_traceback(self):
        s, r = standard(), repository()
        r.write("architecture.toml", CONFIG.format(pattern="/api/").replace('id = "own"\n', ""))
        r.commit()
        code, out = migrate(r, s)
        self.assertEqual(code, 2, out)
        self.assertIn("check 2 has no id", out)

    def test_values_that_name_the_old_path_are_not_rewritten(self):
        s, r = standard(), repository()
        r.write("architecture.toml", CONFIG.format(pattern="/api/").replace(
            'why = "the page\'s handler"', 'why = "architecture.toml is counted"'))
        r.commit()
        code, out = migrate(r, s)
        self.assertEqual(code, 0, out)
        text = r.read(".tehas/architecture.toml").decode()
        self.assertIn('why = "architecture.toml is counted"', text)

    def test_crlf_in_a_rewritten_file_is_kept(self):
        s, r = standard(), repository()
        r.write("AGENTS.md", AGENTS.replace("\n", "\r\n"))
        r.commit()
        migrate(r, s)
        data = r.read("AGENTS.md")
        self.assertIn(b"tehas-standard v2.1 (`.tehas/tehas.toml`):\r\n", data)
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))

    def test_one_id_in_two_libraries_is_refused(self):
        s = standard()
        s.write("v2.1/checks/ts.toml", LIBRARY.format(pattern="/api/").replace('profile = "rust"', 'profile = "ts"'))
        s.commit("v2.1y")
        r = repository()
        code, out = run("migrate", "--version", "v2.1", "--root", r.root, "--from", s.root, "--ref", "refs/tags/v2.1y", "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("check routes is defined by v2.1/checks/rust.toml too", out)

    def test_sync_refuses_a_pinned_symlink(self):
        s, r = standard(), repository()
        migrate(r, s)
        r.commit()
        os.remove(os.path.join(r.root, "scripts/architecture_test.py"))
        os.symlink("architecture.py", os.path.join(r.root, "scripts/architecture_test.py"))
        code, out = run("sync", "--version", "v2.1", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("scripts/architecture_test.py: a symlink", out)


def with_kit(s, files, tag):
    """The standard `s` with the oracle kit `files` ({name: text}) and its list, committed at `tag`."""
    lines = []
    for name, text in sorted(files.items()):
        s.write(f"tools/oracle/kit/{name}", text)
        lines.append(f"{hashlib.sha256(text.encode()).hexdigest()}  kit/{name}\n")
    s.write("tools/oracle.sha256", "".join(lines))
    s.commit(tag)
    return s


ORACLE = {"prototype/oracle/oracle.config.js": "export default {};\n",
          "prototype/oracle/scenarios.js": "export const scenarios = [];\n"}


class OracleKit(unittest.TestCase):
    def kit_standard(self):
        s = standard(tag=None)
        return with_kit(s, {"run.js": "// run\n", "poll.js": "// poll\n"}, "v2.1")

    def test_migrate_vendors_and_pins_the_kit_for_a_repository_with_an_oracle(self):
        s, r = self.kit_standard(), repository(extra=ORACLE)
        code, out = migrate(r, s)
        self.assertEqual(code, 0, out)
        self.assertEqual(r.read("prototype/oracle/kit/run.js"), b"// run\n")
        sums = tomllib.loads(r.read(".tehas/tehas.toml").decode())["sha256"]
        self.assertEqual(sums["prototype/oracle/kit/poll.js"], hashlib.sha256(b"// poll\n").hexdigest())
        r.commit()
        # the architecture script checks each vendored kit file by its pin
        code, out = architecture(r)
        self.assertEqual(code, 0, out)
        r.write("prototype/oracle/kit/run.js", "// changed\n")
        r.commit()
        code, out = architecture(r)
        self.assertEqual(code, 2, out)
        self.assertIn("prototype/oracle/kit/run.js: sha256", out)

    def test_migrate_vendors_no_kit_without_an_oracle(self):
        s, r = self.kit_standard(), repository()
        code, out = migrate(r, s)
        self.assertEqual(code, 0, out)
        self.assertFalse(r.exists("prototype/oracle/kit/run.js"))

    def test_sync_takes_the_kit_whole_adding_changing_and_removing_files(self):
        s, r = self.kit_standard(), repository(extra=ORACLE)
        migrate(r, s)
        r.commit()
        s.write("v2.2/coding.md", "# Coding standard v2.2\n")
        s.write("v2.2/checks/rust.toml", LIBRARY.format(pattern="/api/"))
        sh("git", "rm", "-q", "tools/oracle/kit/poll.js", cwd=s.root)
        with_kit(s, {"run.js": "// run, changed\n", "serve.js": "// serve\n"}, "v2.2")
        code, out = run("sync", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertEqual(r.read("prototype/oracle/kit/run.js"), b"// run, changed\n")
        self.assertEqual(r.read("prototype/oracle/kit/serve.js"), b"// serve\n")
        self.assertFalse(r.exists("prototype/oracle/kit/poll.js"))
        sums = tomllib.loads(r.read(".tehas/tehas.toml").decode())["sha256"]
        self.assertEqual(sorted(p for p in sums if p.startswith("prototype/")),
                         ["prototype/oracle/kit.sha256", "prototype/oracle/kit/run.js",
                          "prototype/oracle/kit/serve.js"])
        self.assertEqual(r.read("prototype/oracle/kit.sha256"), s.read("tools/oracle.sha256"))
        staged = subprocess.run(["git", "diff", "--cached", "--name-status"], cwd=r.root,
                                capture_output=True, text=True).stdout
        self.assertIn("D\tprototype/oracle/kit/poll.js", staged)

    def test_sync_gives_the_kit_to_a_repository_whose_oracle_came_after_its_move(self):
        s, r = self.kit_standard(), repository()
        migrate(r, s)
        r.commit()
        for path, text in ORACLE.items():
            r.write(path, text)
        r.commit()
        code, out = run("sync", "--version", "v2.1", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertEqual(r.read("prototype/oracle/kit/run.js"), b"// run\n")
        self.assertIn("prototype/oracle/kit/run.js", out)

    def test_sync_to_the_same_version_with_a_kit_changes_nothing(self):
        s, r = self.kit_standard(), repository(extra=ORACLE)
        migrate(r, s)
        r.commit()
        before = r.tree()
        code, out = run("sync", "--version", "v2.1", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertEqual(r.tree(), before)

    def test_a_pinned_kit_and_a_version_without_one_is_refused(self):
        s, r = self.kit_standard(), repository(extra=ORACLE)
        migrate(r, s)
        r.commit()
        s.write("v2.2/coding.md", "# Coding standard v2.2\n")
        s.write("v2.2/checks/rust.toml", LIBRARY.format(pattern="/api/"))
        sh("git", "rm", "-q", "-r", "tools/oracle", "tools/oracle.sha256", cwd=s.root)
        s.commit("v2.2")
        before = r.tree()
        code, out = run("sync", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("pinned, and the standard at v2.2 has no tools/oracle.sha256", out)
        self.assertEqual(r.tree(), before)

    def test_a_kit_file_that_is_not_its_listed_hash_is_refused(self):
        s = standard(tag=None)
        s.write("tools/oracle/kit/run.js", "// run\n")
        s.write("tools/oracle.sha256", "0" * 64 + "  kit/run.js\n")
        s.commit("v2.1")
        r = repository(extra=ORACLE)
        code, out = migrate(r, s)
        self.assertEqual(code, 2, out)
        self.assertIn("tools/oracle/kit/run.js at v2.1: missing, or not the sha256", out)

    def test_sync_removes_only_kit_files_and_the_products_files_beside_it_stay(self):
        extra = dict(ORACLE, **{"prototype/oracle/notes.js": "// the product's own\n"})
        s, r = self.kit_standard(), repository(extra=extra)
        migrate(r, s)
        r.commit()
        s.write("v2.2/coding.md", "# Coding standard v2.2\n")
        s.write("v2.2/checks/rust.toml", LIBRARY.format(pattern="/api/"))
        sh("git", "rm", "-q", "tools/oracle/kit/poll.js", cwd=s.root)
        with_kit(s, {"run.js": "// run\n"}, "v2.2")
        code, out = run("sync", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertFalse(r.exists("prototype/oracle/kit/poll.js"))
        for path, text in extra.items():
            self.assertEqual(r.read(path), text.encode(), path)

    def test_a_symlinked_kit_folder_is_refused_and_nothing_outside_it_changes(self):
        s, r = self.kit_standard(), repository(extra=ORACLE)
        migrate(r, s)
        r.commit()
        outside = Git()
        outside.write("poll.js", "// not the kit\n")
        outside.write("run.js", "// not the kit\n")
        outside.commit()
        sh("git", "rm", "-q", "-r", "prototype/oracle/kit", cwd=r.root)
        os.symlink(outside.root, os.path.join(r.root, "prototype/oracle/kit"))
        s.write("v2.2/coding.md", "# Coding standard v2.2\n")
        s.write("v2.2/checks/rust.toml", LIBRARY.format(pattern="/api/"))
        sh("git", "rm", "-q", "tools/oracle/kit/poll.js", cwd=s.root)
        with_kit(s, {"run.js": "// run, changed\n"}, "v2.2")
        code, out = run("sync", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("prototype/oracle/kit: a symlink", out)
        self.assertEqual(outside.read("poll.js"), b"// not the kit\n")
        self.assertEqual(outside.read("run.js"), b"// not the kit\n")

    def test_a_pin_that_leaves_the_kit_folder_is_refused_and_the_config_stays(self):
        s, r = self.kit_standard(), repository(extra=ORACLE)
        migrate(r, s)
        r.commit()
        text = r.read(".tehas/tehas.toml").decode() + '"prototype/oracle/kit/../oracle.config.js" = "' + "0" * 64 + '"\n'
        r.write(".tehas/tehas.toml", text)
        r.commit()
        s.write("v2.2/coding.md", "# Coding standard v2.2\n")
        s.write("v2.2/checks/rust.toml", LIBRARY.format(pattern="/api/"))
        s.commit("v2.2")
        code, out = run("sync", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("not a file directly in prototype/oracle/kit/", out)
        self.assertEqual(r.read("prototype/oracle/oracle.config.js"), ORACLE["prototype/oracle/oracle.config.js"].encode())


class OracleKitWhole(unittest.TestCase):
    """The real kit, its list and its own self-check, and files the kit does not list."""

    def real_kit_standard(self):
        s = standard(tag=None)
        kit = os.path.join(HERE, "oracle", "kit")
        files = {}
        for name in sorted(os.listdir(kit)):
            with open(os.path.join(kit, name), encoding="utf-8") as f:
                files[name] = f.read()
        return with_kit(s, files, "v2.1")

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_a_synced_kit_passes_its_own_self_check_and_a_changed_file_fails_it(self):
        s, r = self.real_kit_standard(), repository(extra=ORACLE)
        migrate(r, s)
        r.commit()
        code, out = run("sync", "--version", "v2.1", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        check = ("import('./prototype/oracle/kit/config.js')"
                 ".then((m) => { const bad = m.checkKit(); console.log(bad.join('\\n')); process.exit(bad.length ? 1 : 0); })")
        env = {k: v for k, v in os.environ.items() if k != "ORACLE_KIT_HASHES"}
        p = subprocess.run(["node", "--input-type=module", "-e", check], cwd=r.root, env=env,
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        with open(os.path.join(r.root, "prototype/oracle/kit/poll.js"), "a") as f:
            f.write("// changed\n")
        p = subprocess.run(["node", "--input-type=module", "-e", check], cwd=r.root, env=env,
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("kit/poll.js differs from its hash", p.stdout)

    def test_a_file_the_kit_does_not_list_is_refused_by_migrate_and_by_sync(self):
        s = with_kit(standard(tag=None), {"run.js": "// run\n"}, "v2.1")
        r = repository(extra=dict(ORACLE, **{"prototype/oracle/kit/mine.js": "// left here\n"}))
        before = r.tree()
        code, out = migrate(r, s)
        self.assertEqual(code, 2, out)
        self.assertIn("prototype/oracle/kit/mine.js: in the kit folder, and the standard's kit does not list it", out)
        self.assertEqual(r.tree(), before)
        r2 = repository(extra=ORACLE)
        migrate(r2, s)
        r2.commit()
        r2.write("prototype/oracle/kit/mine.js", "// left here\n")
        r2.commit()
        code, out = run("sync", "--version", "v2.1", "--root", r2.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("prototype/oracle/kit/mine.js: in the kit folder", out)
        self.assertEqual(r2.read("prototype/oracle/kit/mine.js"), b"// left here\n")


def stamp(s, version, date, line="std4"):
    """A date stamp of the line on the current commit, its subject naming the
    version, and the head moved onto it (tag.py moves it at every stamp)."""
    sh("git", "tag", "-a", "-m", f"tehas-standard {version}\n\nNotes.\n\n"
                                 f"References at stamp time ({date} UTC): NOT VERIFIED\n", date, cwd=s.root)
    sh("git", "tag", "-f", "-a", "-m", f"tehas-standard {line} head at {date}\n\nNotes.\n", line, cwd=s.root)


def stamped_standard(pattern="/api/", line="std4"):
    """A standard holding the living line std4/ (or `line`): the line's
    directory, its first stamp, the date tag 2026-12-04 naming std4.0, and
    the head `std4` on it."""
    s = Git()
    s.write(f"{line}/coding.md", f"# Coding standard {line}\n")
    s.write(f"{line}/checks/rust.toml", LIBRARY.format(pattern=pattern))
    for name in ("architecture.py", "architecture_test.py", "api_changes.py", "api_changes_test.py"):
        s.write(f"tools/{name}", real(name))
    s.commit()
    stamp(s, f"{line}.0", "2026-12-04", line)
    return s


def next_stamp(s, minor, date, pattern="/api/", script=None):
    """A new commit of the line, stamped by its date, the head on it."""
    s.write("std4/checks/rust.toml", LIBRARY.format(pattern=pattern) + f"# stamped at std4.{minor}\n")
    if script is not None:
        s.write("tools/architecture_test.py", script)
    s.commit()
    stamp(s, f"std4.{minor}", date)


class LivingLine(unittest.TestCase):
    """A living line (stamps are date tags, the head on the latest): a bare
    `std4` follows the line and vendors no library, `--stamp` freezes."""

    def followed(self):
        s, r = stamped_standard(), repository()
        code, out = run("migrate", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        r.commit()
        return s, r

    def test_a_follower_names_the_line_and_vendors_no_library(self):
        s, r = stamped_standard(), repository()
        code, out = run("migrate", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertIn("std4, following the line (head at 2026-12-04)", out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"], {"url": URL, "version": "std4"})
        self.assertEqual(pointer["checks"]["profiles"], ["rust"])
        self.assertNotIn(".tehas/checks/rust.toml", pointer["sha256"])
        self.assertIn("scripts/architecture.py", pointer["sha256"])
        self.assertFalse(r.exists(".tehas/checks/rust.toml"))
        agents = r.read("AGENTS.md").decode()
        self.assertIn("tehas-standard std4 (`.tehas/tehas.toml`)", agents)
        self.assertIn("tree/std4/std4", agents)

    def test_the_pointer_records_the_stamp_that_its_files_are_from(self):
        s, r = self.followed()
        def checks():
            return tomllib.loads(r.read(".tehas/tehas.toml").decode())["checks"]
        self.assertEqual(checks(), {"profiles": ["rust"], "synced": "2026-12-04"})
        next_stamp(s, 1, "2026-12-05", script=b"# a newer test script\n")
        self.assertEqual(run("sync", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")[0], 0)
        self.assertEqual(checks()["synced"], "2026-12-05")
        # A frozen repository names it once, as [standard] stamp.
        self.assertEqual(run("sync", "--version", "std4", "--stamp", "2026-12-04", "--root", r.root, "--from", s.root, "--no-run")[0], 0)
        self.assertEqual(checks(), {"profiles": ["rust"]})

    def test_a_repository_whose_script_is_not_taken_gets_no_key(self):
        s, r = self.followed()
        text = r.read(".tehas/tehas.toml").decode()
        r.write(".tehas/tehas.toml", "".join(x for x in text.splitlines(True) if not x.startswith('"scripts/architecture.py"')).encode())
        r.write("scripts/architecture.py", b"# an older one, kept by hand \xff\n")
        self.assertEqual(run("sync", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")[0], 0)
        self.assertNotIn("synced", tomllib.loads(r.read(".tehas/tehas.toml").decode())["checks"])

    def test_a_line_whose_script_does_not_know_the_key_gets_none(self):
        s, r = self.followed()
        s.write("tools/architecture.py", b"# std4's own, from before\n")
        next_stamp(s, 1, "2026-12-05")
        self.assertEqual(run("sync", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")[0], 0)
        self.assertEqual(tomllib.loads(r.read(".tehas/tehas.toml").decode())["checks"], {"profiles": ["rust"]})

    def test_check_names_the_sync_when_the_heads_scripts_moved(self):
        s, r = self.followed()
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)
        self.assertIn("std4 follows the line, head at 2026-12-04: in step", out)
        next_stamp(s, 1, "2026-12-05", pattern="/api/|Value")
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)  # a library moved; the run reads it from the head itself
        self.assertIn("head at 2026-12-05: in step", out)
        next_stamp(s, 2, "2026-12-06", script=b"# a newer test script\n")
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 1, out)
        self.assertIn("scripts/architecture_test.py differ from the head's", out)
        self.assertIn("dot_tehas.py sync --version std4", out)
        code, out = run("sync", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertEqual(r.read("scripts/architecture_test.py"), b"# a newer test script\n")
        r.commit()
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)
        self.assertIn("in step", out)

    def test_a_stamp_freezes_and_vendors_the_libraries(self):
        s, r = self.followed()
        next_stamp(s, 1, "2026-12-05", pattern="/api/|Value")
        code, out = run("sync", "--version", "std4", "--stamp", "2026-12-04", "--root", r.root,
                        "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertIn("std4, frozen at 2026-12-04", out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"], {"url": URL, "version": "std4", "stamp": "2026-12-04"})
        self.assertEqual(r.read(".tehas/checks/rust.toml"), LIBRARY.format(pattern="/api/").encode())
        self.assertEqual(pointer["sha256"][".tehas/checks/rust.toml"],
                         hashlib.sha256(LIBRARY.format(pattern="/api/").encode()).hexdigest())
        self.assertIn("tree/2026-12-04/std4", r.read("AGENTS.md").decode())
        r.commit()
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)
        self.assertIn("std4 frozen at 2026-12-04; the line's head is 2026-12-05", out)

    def test_following_again_takes_the_vendored_library_out(self):
        s, r = self.followed()
        code, out = run("sync", "--version", "std4", "--stamp", "2026-12-04", "--root", r.root,
                        "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        r.commit()
        code, out = run("sync", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"], {"url": URL, "version": "std4"})
        self.assertNotIn(".tehas/checks/rust.toml", pointer["sha256"])
        self.assertFalse(r.exists(".tehas/checks/rust.toml"))
        self.assertIn("tree/std4/std4", r.read("AGENTS.md").decode())

    def test_a_named_stamp_from_before_dates_is_taken(self):
        # named stamps are v3's (v3.0, v3.1), made before stamps were dates
        s, r = stamped_standard(line="v3"), repository()
        code, out = run("migrate", "--version", "v3", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        r.commit()
        sh("git", "tag", "-a", "-m", "tehas-standard v3.0\n\nNotes.\n", "v3.0", cwd=s.root)
        code, out = run("sync", "--version", "v3", "--stamp", "v3.0", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"]["stamp"], "v3.0")
        code, out = run("sync", "--version", "v3.0", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"], {"url": URL, "version": "v3.0"})

    def test_from_std4_a_major_is_named_stdn(self):
        s, r = stamped_standard(), repository()
        code, out = run("migrate", "--version", "v4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("v4: from std4 a major is named stdN; write std4", out)

    def test_std3_is_taken_as_v3(self):
        s, r = stamped_standard(line="v3"), repository()
        code, out = run("migrate", "--version", "std3", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"], {"url": URL, "version": "v3"})

    def test_a_stamp_of_another_line_is_refused(self):
        s, r = self.followed()
        s.write("v5/coding.md", "# Coding standard v5\n")
        s.commit()
        stamp(s, "v5.0", "2026-12-05", line="v5")
        code, out = run("sync", "--version", "std4", "--stamp", "2026-12-05", "--root", r.root,
                        "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("not an annotated tag naming a version of std4", out)
        code, out = run("sync", "--version", "std4", "--stamp", "latest", "--root", r.root,
                        "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("a stamp of std4, its date tag", out)

    def test_a_stamp_goes_with_a_line(self):
        s, r = self.followed()
        code, out = run("sync", "--version", "std4.0", "--stamp", "2026-12-04", "--root", r.root,
                        "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("--stamp goes with a line", out)

    def test_a_line_with_no_head_is_refused(self):
        s, r = stamped_standard(), repository()
        sh("git", "tag", "-d", "std4", cwd=s.root)
        code, out = run("migrate", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("std4 has no head tag", out)

    def test_a_head_that_is_not_on_its_stamp_is_refused(self):
        s, r = stamped_standard(), repository()
        s.write("std4/coding.md", "# Coding standard std4, work in progress\n")
        s.commit()
        sh("git", "tag", "-f", "-a", "-m", "tehas-standard std4 head at 2026-12-04\n\nNotes.\n", "std4", cwd=s.root)
        code, out = run("migrate", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("not on the head's commit", out)

    def test_a_head_with_another_subject_is_refused(self):
        s, r = stamped_standard(), repository()
        sh("git", "tag", "-f", "-a", "-m", "the head\n", "std4", cwd=s.root)
        code, out = run("migrate", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("head tag's subject must read", out)

    def test_a_ref_that_is_not_the_head_is_refused(self):
        s, r = stamped_standard(), repository()
        s.write("std4/coding.md", "# Coding standard std4, work in progress\n")
        s.commit()
        code, out = run("migrate", "--version", "std4", "--root", r.root, "--from", s.root,
                        "--ref", "refs/heads/main", "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("is not the line's head", out)

    def test_a_frozen_pointer_has_nothing_to_follow(self):
        s, r = standard(), repository()
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)
        self.assertIn("v2: a frozen stamp; nothing to follow", out)
        migrate(r, s)
        r.commit()
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)
        self.assertIn("v2.1: a frozen stamp", out)


class AgentsLink(unittest.TestCase):
    """The link rewrite keeps the punctuation after the link (issue 77)."""

    def test_punctuation_after_the_link_stays(self):
        base = "https://github.com/tehas-app/tehas-standard/tree/main/v3"
        for after in (", a draft, read at main", ". Read it first.", ") for the rules", "; then", ""):
            with self.subTest(after=after):
                text = f"This repository follows tehas-standard v3 ({base}{after}\n"
                got = dot_tehas.agents(text, "v3.0", "v3.0", "v3")
                self.assertIn(f"tehas-standard/tree/v3.0/v3{after}\n", got)

    def test_a_minor_directory_is_replaced_whole(self):
        text = "see https://github.com/tehas-app/tehas-standard/tree/2026-11-30/v2.1, then\n"
        got = dot_tehas.agents(text, "v3.0", "v3.0", "v3")
        self.assertIn("tree/v3.0/v3, then", got)


def turned_standard():
    """A standard whose v2 turned living at v2.1: `v2/` and `v2.1/` with
    their date tags as history, then the v2.1 text carried into `v2/` on a
    later commit, stamped by the date tag 2026-12-04 naming v2.1, and the
    head `v2` on it."""
    s = Git()
    s.write("v2/coding.md", "# Coding standard v2\n")
    for name in ("architecture.py", "architecture_test.py", "api_changes.py", "api_changes_test.py"):
        s.write(f"tools/{name}", real(name))
    s.commit()
    sh("git", "tag", "-a", "-m", "tehas-standard v2\n\nNotes.\n", "2026-11-26", cwd=s.root)
    s.write("v2.1/coding.md", "# Coding standard v2.1\n")
    s.write("v2.1/checks/rust.toml", LIBRARY.format(pattern="/api/"))
    s.commit()
    sh("git", "tag", "-a", "-m", "tehas-standard v2.1\n\nNotes.\n", "2026-11-30", cwd=s.root)
    s.write("v2/coding.md", "# Coding standard v2.1\n")
    s.write("v2/checks/rust.toml", LIBRARY.format(pattern="/api/"))
    sh("git", "rm", "-q", "-r", "v2.1", cwd=s.root)
    s.commit()
    stamp(s, "v2.1", "2026-12-04", line="v2")
    return s


class TurnedLiving(unittest.TestCase):
    """v2 turned living at v2.1: a bare `v2` with no stamp stays the frozen
    v2 of history, so taking the line freezes at its head with a stamp, and
    history (`v2.1/` in the date tag 2026-11-30) reads as it did."""

    def test_the_line_freezes_at_its_head_and_reads_the_line_directory(self):
        s, r = turned_standard(), repository()
        code, out = run("migrate", "--version", "v2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertIn("v2, frozen at 2026-12-04, the line's head", out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"]["version"], "v2")
        self.assertEqual(pointer["standard"]["stamp"], "2026-12-04")
        self.assertEqual(r.read(".tehas/checks/rust.toml"), s.read("v2/checks/rust.toml"))
        self.assertIn("tree/2026-12-04/v2", r.read("AGENTS.md").decode())

    def test_history_is_still_taken_at_its_date_tag(self):
        s, r = turned_standard(), repository()
        code, out = run("migrate", "--version", "v2.1", "--root", r.root, "--from", s.root,
                        "--ref", "refs/tags/2026-11-30", "--no-run")
        self.assertEqual(code, 0, out)
        pointer = tomllib.loads(r.read(".tehas/tehas.toml").decode())
        self.assertEqual(pointer["standard"], {"url": URL, "version": "v2.1"})
        self.assertEqual(r.read(".tehas/checks/rust.toml"), LIBRARY.format(pattern="/api/").encode())
        self.assertIn("tree/2026-11-30/v2.1", r.read("AGENTS.md").decode())

    def test_a_later_stamp_reads_the_line_directory(self):
        s, r = turned_standard(), repository()
        s.write("v2/checks/rust.toml", LIBRARY.format(pattern="/api/") + "# stamped at v2.2\n")
        s.commit()
        stamp(s, "v2.2", "2026-12-06", line="v2")
        code, out = run("migrate", "--version", "v2", "--stamp", "2026-12-06", "--root", r.root,
                        "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.assertEqual(r.read(".tehas/checks/rust.toml"), s.read("v2/checks/rust.toml"))
        self.assertIn("tree/2026-12-06/v2", r.read("AGENTS.md").decode())

    def test_a_stamp_below_the_first_living_stamp_is_refused(self):
        s, r = turned_standard(), repository()
        code, out = run("migrate", "--version", "v2.0", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("below v2's first stamp v2.1", out)

    def test_a_bare_v2_with_no_stamp_is_history_and_a_stamp_names_the_newer_head(self):
        s, r = turned_standard(), repository()
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)
        self.assertIn("v2: a frozen stamp; nothing to follow", out)
        code, out = run("migrate", "--version", "v2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        r.commit()
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)
        self.assertIn("v2 frozen at 2026-12-04.", out)
        s.write("v2/coding.md", "# Coding standard v2.2\n")
        s.commit()
        stamp(s, "v2.2", "2026-12-06", line="v2")
        code, out = run("check", "--root", r.root, "--from", s.root)
        self.assertEqual(code, 0, out)
        self.assertIn("v2 frozen at 2026-12-04; the line's head is 2026-12-06", out)


class Jigs(unittest.TestCase):
    """The standard's jigs (repository.md §10), served as the libraries are:
    a frozen repository vendors and pins them, a follower keeps none."""

    def setUp(self):
        self.s = stamped_standard()
        self.s.write("std4/jigs/program.toml", 'version = "0.4.0"\n')
        self.s.write("std4/jigs/note/jig.toml", 'name = "note"\nversion = "1"\n')
        self.s.write("std4/jigs/note/templates/note.md.j2", "# {{ name }}\n")
        self.s.write("std4/jigs/other/jig.toml", 'name = "other"\nversion = "1"\n')
        self.s.commit()
        stamp(self.s, "std4.1", "2026-12-05")
        self.r = repository()
        code, out = run("migrate", "--version", "std4", "--root", self.r.root, "--from", self.s.root, "--no-run")
        self.assertEqual(code, 0, out)
        self.r.write(".tehas/jigs/jigs.toml",
                     '[jigs.note]\nsource = "std4"\n\n[jigs.mine]\nsource = "own"\n')
        self.r.write(".tehas/jigs/mine/jig.toml", 'name = "mine"\nversion = "1"\n')
        self.r.commit()

    def sync(self, *more):
        code, out = run("sync", "--version", "std4", *more, "--root", self.r.root, "--from", self.s.root,
                        "--no-run")
        self.assertEqual(code, 0, out)
        return tomllib.loads(self.r.read(".tehas/tehas.toml").decode())["sha256"]

    def test_a_stamp_vendors_and_pins_the_jigs_the_repository_names(self):
        pins = self.sync("--stamp", "2026-12-05")
        for p, want in ((".tehas/jigs/note/jig.toml", b'name = "note"\nversion = "1"\n'),
                        (".tehas/jigs/note/templates/note.md.j2", b"# {{ name }}\n"),
                        (".tehas/jigs/program.toml", b'version = "0.4.0"\n')):
            self.assertEqual(self.r.read(p), want)
            self.assertEqual(pins[p], hashlib.sha256(want).hexdigest())
        self.assertFalse(self.r.exists(".tehas/jigs/other"), "only the jigs jigs.toml names")
        self.assertNotIn(".tehas/jigs/mine/jig.toml", pins, "the repository's own jig is its own")
        self.assertTrue(self.r.exists(".tehas/jigs/mine/jig.toml"))

    def test_following_again_takes_the_vendored_jigs_out(self):
        self.sync("--stamp", "2026-12-05")
        self.r.commit()
        pins = self.sync()
        self.assertFalse([p for p in pins if p.startswith(".tehas/jigs/")])
        self.assertFalse(self.r.exists(".tehas/jigs/note/jig.toml"))
        self.assertFalse(self.r.exists(".tehas/jigs/program.toml"))
        self.assertTrue(self.r.exists(".tehas/jigs/mine/jig.toml"))

    def test_a_new_stamp_replaces_the_vendored_jig(self):
        self.sync("--stamp", "2026-12-05")
        self.r.commit()
        self.s.write("std4/jigs/note/jig.toml", 'name = "note"\nversion = "2"\n')
        self.s.commit()
        stamp(self.s, "std4.2", "2026-12-06")
        pins = self.sync("--stamp", "2026-12-06")
        self.assertEqual(self.r.read(".tehas/jigs/note/jig.toml"), b'name = "note"\nversion = "2"\n')
        self.assertEqual(pins[".tehas/jigs/note/jig.toml"],
                         hashlib.sha256(b'name = "note"\nversion = "2"\n').hexdigest())

    def test_a_jig_the_standard_does_not_have_is_refused(self):
        self.r.write(".tehas/jigs/jigs.toml", '[jigs.nope]\nsource = "std4"\n')
        self.r.commit()
        code, out = run("sync", "--version", "std4", "--stamp", "2026-12-05", "--root", self.r.root,
                        "--from", self.s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn("has no std4/jigs/nope/", out)


class Paths(unittest.TestCase):
    """What the tool writes or removes is a plain path inside the
    repository, and a run that is refused has changed nothing."""

    def moved(self):
        s, r = standard(), repository()
        migrate(r, s)
        r.commit()
        s.write("v2.2/coding.md", "# Coding standard v2.2\n")
        s.write("v2.2/checks/rust.toml", LIBRARY.format(pattern="/api/|Value"))
        s.commit("v2.2")
        return s, r

    def test_sync_refuses_a_symlinked_folder_and_writes_nothing_outside(self):
        s, r = self.moved()
        outside = Git()
        outside.write("rust.toml", "# not the library\n")
        outside.commit()
        sh("git", "rm", "-q", "-r", ".tehas/checks", cwd=r.root)
        os.symlink(outside.root, os.path.join(r.root, ".tehas/checks"))
        code, out = run("sync", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn(".tehas/checks: a symlink", out)
        self.assertEqual(outside.read("rust.toml"), b"# not the library\n")

    def test_sync_refuses_a_pinned_path_that_is_not_plain_and_removes_nothing(self):
        s, r = stamped_standard(), repository()
        s.write("std4/jigs/program.toml", 'version = "0.4.0"\n')
        s.commit()
        stamp(s, "std4.1", "2026-12-05")
        code, out = run("migrate", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 0, out)
        text = r.read(".tehas/tehas.toml").decode() + '".tehas/jigs/../../src/web.rs" = "' + "0" * 64 + '"\n'
        r.write(".tehas/tehas.toml", text)
        r.commit()
        before = r.tree()
        code, out = run("sync", "--version", "std4", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertIn(".tehas/jigs/../../src/web.rs: not a plain path", out)
        self.assertTrue(r.exists("src/web.rs"))
        self.assertEqual(r.tree(), before)

    def test_sync_that_is_refused_has_written_no_file(self):
        s, r = self.moved()
        text = r.read(".tehas/tehas.toml").decode() + '"scripts/verify.sh" = "' + "0" * 64 + '"\n'
        r.write(".tehas/tehas.toml", text)
        r.commit()
        library = r.read(".tehas/checks/rust.toml")
        code, out = run("sync", "--version", "v2.2", "--root", r.root, "--from", s.root, "--no-run")
        self.assertEqual(code, 2, out)
        self.assertEqual(r.read(".tehas/checks/rust.toml"), library)

    def test_migrate_refuses_a_destination_that_is_not_tracked_and_moves_nothing(self):
        s, r = standard(), repository()
        os.makedirs(os.path.join(r.root, ".tehas"))
        with open(os.path.join(r.root, ".tehas/architecture.toml"), "w") as f:
            f.write("# someone's draft\n")
        before = r.tree()
        code, out = migrate(r, s)
        self.assertEqual(code, 2, out)
        self.assertIn(".tehas/architecture.toml: here already and not tracked", out)
        self.assertTrue(r.exists("tehas.toml"))
        self.assertTrue(r.exists("architecture.toml"))
        self.assertEqual(r.tree(), before)
        self.assertEqual(r.read(".tehas/architecture.toml"), b"# someone's draft\n")

    def test_migrate_refuses_a_file_it_cannot_read_and_moves_nothing(self):
        s, r = standard(), repository()
        r.write("AGENTS.md", b"\xff\xfe not utf-8, names tehas.toml\n")
        r.commit()
        before = r.tree()
        code, out = migrate(r, s)
        self.assertEqual(code, 2, out)
        self.assertIn("AGENTS.md: not UTF-8", out)
        self.assertTrue(r.exists("tehas.toml"))
        self.assertEqual(r.tree(), before)


if __name__ == "__main__":
    unittest.main()
