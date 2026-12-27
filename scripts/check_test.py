#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Tests of scripts/check.py's tag rules, on a throwaway git repository
that holds one living line, its stamps and its head. No network.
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
import check  # noqa: E402

# git sets these for a hook, and they win over `-C` and the working
# directory: what is made here would land in the repository they name.
for name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[name]

ROW = ("| `std5` (the line; stamps `std5.0` and up) | coding | architecture | plugins | contracts | patterns | "
       "`std5.0` stamped `2026-12-14`, not verified: no reference yet. "
       "`std5.1` stamped `2026-12-15`, not verified: one more check. "
       "The head `std5` sits at `2026-12-15`. |\n")


def versions(row=ROW):
    return ("# Versions\n\n## The versions\n\n| Version | Coding | Architecture | Plugins | Contracts | Patterns "
            "| Status |\n| --- | --- | --- | --- | --- | --- | --- |\n" + row + "\n## After\n")


class Line(unittest.TestCase):
    """A repository with the line std5: std5.0 stamped 2026-12-14 and
    std5.1 stamped 2026-12-15, the head `std5` on the second."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name).resolve()
        patch = mock.patch.object(check, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "test")
        self.write("std5/coding.md", "# Coding standard std5\n")
        self.write("VERSIONS.md", versions())
        self.commit()
        self.tag("2026-12-14", "tehas-standard std5.0")
        self.write("std5/coding.md", "# Coding standard std5\n\nOne more check.\n")
        self.commit()
        self.tag("2026-12-15", "tehas-standard std5.1")
        self.tag("std5", "tehas-standard std5 head at 2026-12-15")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def write(self, path, text):
        full = self.root / path
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(text, encoding="utf-8")
        self.git("add", path)

    def commit(self):
        self.git("commit", "-q", "-m", "x")

    def tag(self, name, subject):
        self.git("tag", "-a", "-m", f"{subject}\n\nNotes.\n\nReferences at 2026-12-15 UTC: NOT VERIFIED\n", name)

    def failures(self):
        return check.tagged_directories() + check.living_lines() + check.stamp_rows()

    def test_a_line_with_its_stamps_its_head_and_its_row_holds(self):
        self.assertEqual(self.failures(), [])

    def test_a_named_stamp_of_a_vn_line_is_refused(self):
        self.write("v3/coding.md", "# Coding standard v3\n")
        self.commit()
        self.tag("v3.6", "tehas-standard v3.6")
        self.assertIn("v3.6: a named stamp", "\n".join(check.living_lines()))

    def test_a_named_stamp_of_an_stdn_line_is_refused(self):
        self.tag("std5.2", "tehas-standard std5.2")
        self.assertIn("std5.2: a named stamp", "\n".join(check.living_lines()))

    def test_a_named_stamp_of_a_line_with_no_other_tag_names_its_directory(self):
        self.tag("std6.0", "tehas-standard std6.0")
        bad = "\n".join(check.living_lines())
        self.assertIn("std6.0: a named stamp", bad)
        self.assertIn("std6/: the line has tags, and main holds no directory std6/", bad)

    def test_a_stamp_the_row_names_and_no_tag_holds_is_named(self):
        self.git("tag", "-d", "2026-12-14")
        self.assertIn("VERSIONS.md: the row for std5 names `2026-12-14`, and there is no such tag",
                      "\n".join(check.stamp_rows()))

    def test_a_date_in_the_row_that_stamps_another_line_is_named(self):
        self.write("std4/coding.md", "# Coding standard std4\n")
        self.commit()
        self.tag("2026-12-16", "tehas-standard std4.0")
        self.tag("std4", "tehas-standard std4 head at 2026-12-16")
        self.write("VERSIONS.md", versions(
            "| `std4` (the line) | c | a | p | c | p | `std4.0` stamped `2026-12-16`, not verified. |\n"
            + ROW.replace("The head", "It follows `2026-12-16`. The head")))
        self.commit()
        self.assertIn("VERSIONS.md: the row for std5 names `2026-12-16`, and that tag stamps std4.0",
                      "\n".join(check.stamp_rows()))

    def test_a_row_of_frozen_history_may_name_a_date_that_is_no_tag(self):
        self.write("VERSIONS.md", versions(
            "| `v2` | c | a | p | c | p | tag `2026-11-26`; conformant (round `2026-12-03`) |\n" + ROW))
        self.commit()
        self.assertEqual(check.stamp_rows(), [])


if __name__ == "__main__":
    unittest.main()
