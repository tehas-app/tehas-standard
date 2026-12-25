#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Tests of scripts/tag.py's round: which references a clean round needs
and what its note says. The releases and their architecture runs are
stubbed; the repositories are throwaway git repositories. No network.
Run: python3 -I -m unittest discover -s scripts -p '*_test.py'"""

import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tag  # noqa: E402

# git sets these for a hook, and they win over `-C` and the working
# directory: what is made here would land in the repository they name.
for name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[name]


def make_repo(path: pathlib.Path) -> pathlib.Path:
    path.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    return path.resolve()


class Round(unittest.TestCase):
    """A round at v3.2, its references stubbed: each repository's latest
    release declaring v3 is v1.0.0, and it holds unless its path is in
    `failing`."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = pathlib.Path(self.tmp.name)
        self.repos = {role: make_repo(base / f"checkout-{n}") for n, role in enumerate(tag.REFERENCES)}
        self.failing = set()
        patches = [
            mock.patch.object(tag, "references", lambda repo: {"v3": "v1.0.0"}),
            mock.patch.object(tag, "conformant",
                              lambda repo, app_tag, version, source=None:
                              (repo not in self.failing, "a check failed")),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def run_round(self, roles):
        return tag.round_lines({r: self.repos[r] for r in roles}, only="v3.2", source="HEAD")

    def assert_note_names_every_role(self, for_version):
        self.assertEqual([line.split(":")[0] for line in for_version], list(tag.REFERENCES))
        for line in for_version:
            self.assertNotIn("checkout-", line, "the note names roles, never local directories")

    def test_one_reference_given_is_not_clean(self):
        _, bad, for_version = self.run_round(["factory"])
        self.assertEqual(len(bad), 2)
        self.assertIn("industry: not given", for_version)
        self.assertIn("obeya: not given", for_version)
        self.assert_note_names_every_role(for_version)

    def test_three_references_holding_is_clean(self):
        _, bad, for_version = self.run_round(tag.REFERENCES)
        self.assertEqual(bad, [])
        self.assertEqual(for_version, [f"{r}: v1.0.0 at v3 conformant" for r in tag.REFERENCES])

    def test_one_failing_reference_among_three_is_not_clean(self):
        self.failing.add(self.repos["industry"])
        _, bad, for_version = self.run_round(tag.REFERENCES)
        self.assertEqual(len(bad), 1)
        self.assertIn("industry: v1.0.0 at v3 not conformant", for_version)
        self.assert_note_names_every_role(for_version)

    def test_verify_without_a_role_fails(self):
        _, bad, _ = tag.round_lines({r: self.repos[r] for r in ("factory", "obeya")})
        self.assertEqual(bad, ["industry: not given; the round is not complete"])


class Arguments(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = pathlib.Path(self.tmp.name)
        self.a = make_repo(self.base / "a")
        self.b = make_repo(self.base / "b")

    def test_each_role_its_own_repository(self):
        repos, bad = tag.reference_args([f"factory={self.a}", f"industry={self.b}"])
        self.assertEqual(bad, [])
        self.assertEqual(repos, {"factory": self.a, "industry": self.b})

    def test_a_repeated_repository_is_refused(self):
        _, bad = tag.reference_args([f"factory={self.a}", f"industry={self.a}"])
        self.assertEqual(len(bad), 1)
        self.assertIn("the repository of factory again", bad[0])

    def test_a_worktree_of_the_same_repository_is_refused(self):
        subprocess.run(["git", "-C", str(self.a), "commit", "-q", "--allow-empty", "-m", "x"], check=True,
                       env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org",
                            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org"})
        other = self.base / "a-worktree"
        subprocess.run(["git", "-C", str(self.a), "worktree", "add", "-q", "--detach", str(other)], check=True)
        _, bad = tag.reference_args([f"factory={self.a}", f"obeya={other}"])
        self.assertEqual(len(bad), 1)

    def test_a_role_given_twice_is_refused(self):
        _, bad = tag.reference_args([f"factory={self.a}", f"factory={self.b}"])
        self.assertEqual(bad, [f"--repo factory={self.b}: factory is given twice"])

    def test_a_bare_path_or_unknown_role_is_refused(self):
        _, bad = tag.reference_args([str(self.a), f"annex={self.b}"])
        self.assertEqual(len(bad), 2)


if __name__ == "__main__":
    unittest.main()


class Names(unittest.TestCase):
    """From std4 a major is named stdN; std2 and std3 are v2 and v3."""

    def test_std4_is_a_living_line_after_v3(self):
        self.assertTrue(tag.living("std4.0"))
        self.assertEqual(tag.line_of("std4.2"), "std4")
        self.assertLess(tag.rank_of("v3.9"), tag.rank_of("std4"))
        self.assertLess(tag.rank_of("std4.2"), tag.rank_of("std4.10"))

    def test_std3_is_read_as_v3(self):
        self.assertEqual(tag.same_name("std3"), "v3")
        self.assertEqual(tag.same_name("std3.1"), "v3.1")
        self.assertEqual(tag.same_name("std4"), "std4")

    def test_a_subject_names_exactly_its_version(self):
        self.assertTrue(tag.names("tehas-standard std4.0", "std4.0"))
        self.assertFalse(tag.names("tehas-standard std4.0", "std4"))
        self.assertTrue(tag.HEAD_AT.fullmatch("tehas-standard std4 head at 2026-12-06"))

    def test_v4_is_refused_naming_std4(self):
        with mock.patch.object(tag, "git", return_value=""):
            self.assertEqual(tag.preflight("v4.0"), ["v4.0: from std4 a major is named stdN; stamp std4.0"])


class Closed(unittest.TestCase):
    """v3 is closed at v3.5; an addition goes to std4 (owner 2026-12-06)."""

    def test_a_new_version_of_a_closed_line_is_refused(self):
        with mock.patch.object(tag, "git", return_value=""):
            self.assertEqual(tag.preflight("v3.6"), ["v3.6: the line v3 is closed at v3.5; an addition goes to std4"])


class Waiting(unittest.TestCase):
    """A stamp's note carries the changelog's section, so no entry may wait."""

    def test_an_entry_that_waits_stops_a_stamp(self):
        with tempfile.TemporaryDirectory() as held:
            root = pathlib.Path(held)
            (root / "std5").mkdir()
            (root / "std5/coding.md").write_text("x\n")
            (root / "VERSIONS.md").write_text("std5.9\n")
            (root / "CHANGELOG.md").write_text("## std5.9\n\n- A.\n")

            def waits():
                return [b for b in tag.preflight("std5.9") if b.startswith("changelog.d/")]

            with mock.patch.object(tag, "ROOT", root), mock.patch.object(tag, "git", return_value=""), \
                    mock.patch.object(tag, "git_ok", return_value=None):
                self.assertEqual(waits(), [])
                (root / "changelog.d").mkdir()
                (root / "changelog.d/12.md").write_text("- B.\n")
                self.assertEqual(len(waits()), 1)
