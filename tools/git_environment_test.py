#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""A test file that makes git repositories of its own leaves the repository
that git's variables name alone. git sets them for a hook, and they win over
`-C` and the working directory. No network. Run:
python3 -I -m unittest discover -s tools -p '*_test.py'"""

import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent.parent

# Each test file that starts git, and how it makes a repository of its own.
MAKES = {
    "scripts/check_test.py": "c = t.Line('test_a_line_with_its_stamps_its_head_and_its_row_holds'); c.setUp(); c.doCleanups()",
    "scripts/tag_test.py": "assert (t.make_repo(pathlib.Path(d) / 'r') / '.git').is_dir()",
    "tools/api_changes_test.py": "t.Repo(pathlib.Path(d)).commit({}, 'v1')",
    "tools/architecture_test.py": "r = t.Repo(); r.write('a', 'a'); r.commit()",
    "tools/dot_tehas_test.py": "r = t.Git(); r.write('a', 'a'); r.commit('v1')",
}

RUN = """
import importlib, pathlib, sys, tempfile, unittest
sys.dont_write_bytecode = True
sys.path.insert(0, {folder!r})
t = importlib.import_module({name!r})
with tempfile.TemporaryDirectory() as d:
    {make}
unittest.case.doModuleCleanups()
"""


def clean():
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git(root, *args):
    who = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    return subprocess.run(["git", *who, *args], cwd=root, env=clean(), check=True, capture_output=True, text=True).stdout


class GitEnvironment(unittest.TestCase):
    def test_no_test_file_touches_the_repository_git_names(self):
        for path, make in MAKES.items():
            with self.subTest(path), tempfile.TemporaryDirectory() as root:
                git(root, "init", "-q", "-b", "main")
                git(root, "commit", "-q", "--allow-empty", "-m", "the only one")
                inner = pathlib.Path(root, ".git")

                def state():
                    return (git(root, "log", "--all", "--format=%s"), git(root, "tag"),
                            git(root, "ls-files"), (inner / "config").read_text())

                before = state()
                file = ROOT / path
                run = RUN.format(folder=str(file.parent), name=file.stem, make=make)
                env = {**clean(), "GIT_DIR": str(inner), "GIT_INDEX_FILE": str(inner / "index")}
                ran = subprocess.run([sys.executable, "-I", "-c", run], env=env, cwd=root, capture_output=True, text=True)
                self.assertEqual(ran.returncode, 0, ran.stderr)
                self.assertEqual(state(), before)

    def test_every_test_file_that_starts_git_is_asked(self):
        ours = pathlib.Path(__file__).resolve()
        found = {str(p.relative_to(ROOT)) for p in ROOT.rglob("*test*.py")
                 if p != ours and '"git"' in p.read_text(encoding="utf-8")}
        self.assertEqual(found, set(MAKES))


if __name__ == "__main__":
    unittest.main()
