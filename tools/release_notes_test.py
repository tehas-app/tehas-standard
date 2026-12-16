#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Tests of tools/release_notes.py, on the real notes files in
tools/testdata/release-notes/ and on faults seeded into copies of them.
No network. Run: python3 -I -m unittest discover -s tools -p '*_test.py'"""

import contextlib
import io
import os
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import release_notes  # noqa: E402

DATA = os.path.join(HERE, "testdata", "release-notes")

# The six real notes files, each with the tag, the previous tag and the
# repository its name and its release give it.
CASES = {
    "tehas-factory-v2.2.0-alpha.1.md": ("v2.2.0-alpha.1", "v2.1.0", "tehas-app/tehas-factory"),
    "tehas-factory-v2.2.0-alpha.2.md": ("v2.2.0-alpha.2", "v2.2.0-alpha.1", "tehas-app/tehas-factory"),
    "tehas-industry-v2.2.0-alpha.1.md": ("v2.2.0-alpha.1", "v2.1.0", "tehas-app/tehas-industry"),
    "tehas-industry-v2.2.0-alpha.2.md": ("v2.2.0-alpha.2", "v2.2.0-alpha.1", "tehas-app/tehas-industry"),
    "tehas-plugin-github-v2.0.0-alpha.1.md": ("v2.0.0-alpha.1", "v1.0.0", "tehas-app/tehas-plugin-github"),
    "tehas-plugin-github-v2.0.0-alpha.2.md": ("v2.0.0-alpha.2", "v2.0.0-alpha.1", "tehas-app/tehas-plugin-github"),
}

# The file the seeded faults mutate: the shortest of the six.
BASE = "tehas-industry-v2.2.0-alpha.1.md"


def read(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as handle:
        return handle.read()


def run(text, tag, previous, repo):
    """One checker run on TEXT: the exit status and what it named on
    stderr."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "notes.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = release_notes.main(["--tag", tag, "--previous", previous,
                                     "--repo", repo, path])
    return rc, err.getvalue()


def mutate(old, new):
    """The base notes with OLD replaced by NEW, once, whole lines."""
    text = read(BASE)
    if old not in text:
        raise AssertionError(f"the base file does not hold {old!r}")
    return text.replace(old, new, 1)


class GoodNotes(unittest.TestCase):
    """Each real notes file passes with the arguments its name gives."""

    def test_six_real_files(self):
        self.assertEqual(sorted(os.listdir(DATA)), sorted(CASES))
        for name, (tag, previous, repo) in sorted(CASES.items()):
            with self.subTest(name):
                rc, err = run(read(name), tag, previous, repo)
                self.assertEqual(rc, 0)
                self.assertEqual(err, "")


class SeededFaults(unittest.TestCase):
    """Each seeded fault is named and fails the run."""

    def base_run(self, text):
        tag, previous, repo = CASES[BASE]
        return run(text, tag, previous, repo)

    def assert_fault(self, text, named):
        rc, err = self.base_run(text)
        self.assertEqual(rc, 1)
        self.assertIn(named, err)

    def test_missing_heading(self):
        text = mutate("### Known in this alpha\n", "")
        self.assert_fault(text, "heading missing")

    def test_train_title_bullet(self):
        text = mutate(
            "- Pull requests run a light check that stops at the first failure"
            " (tehas-app/tehas-industry#2938)\n",
            "- Epic-Express 🚂-147-146 💨 (tehas-app/tehas-industry#2938)\n")
        self.assert_fault(text, "reads as a merge title")

    def test_test_name_under_known(self):
        text = mutate(
            "- Nothing is known to be broken in this alpha.",
            "- cycle_pages::test_press_closes fails until the lent token"
            " returns (tehas-app/tehas-industry#2990).")
        self.assert_fault(text, "reads as a test name")

    def test_bullet_without_citation(self):
        text = mutate(
            "- Pull requests run a light check that stops at the first failure"
            " (tehas-app/tehas-industry#2938)\n",
            "- Pull requests run a light check that stops at the first failure\n")
        self.assert_fault(text, "lacks exactly one tehas-app/tehas-industry#N citation")

    def test_wrong_compare_link(self):
        text = mutate("v2.1.0...v2.2.0-alpha.1", "v2.1.0...v2.2.0-alpha.9")
        self.assert_fault(text, "compare link does not name the previous tag and the tag")

    def test_dash_punctuation(self):
        text = mutate(
            "Pull requests run a light check that stops at the first failure",
            "Pull requests run a light check - they stop at the first failure")
        self.assert_fault(text, "dash punctuation")
        text = mutate(
            "- Nothing is known to be broken in this alpha.",
            "- Nothing is known to be broken in this alpha."
            " - a line that stands by itself")
        self.assert_fault(text, "dash punctuation")

    def test_empty_file(self):
        rc, err = self.base_run("")
        self.assertEqual(rc, 1)
        self.assertIn("opening line does not name the tag", err)
        self.assertIn("heading missing", err)

    def test_wrong_previous_tag(self):
        text = mutate("### Changes since v2.1.0\n", "### Changes since v2.0.9\n")
        self.assert_fault(text, "the Changes heading does not name the previous tag v2.1.0")

    def test_citation_outside_parentheses(self):
        text = mutate(
            "- Pull requests run a light check that stops at the first failure"
            " (tehas-app/tehas-industry#2938)\n",
            "- Pull requests run a light check that stops at the first failure"
            " tehas-app/tehas-industry#2938\n")
        self.assert_fault(text, "lacks exactly one tehas-app/tehas-industry#N citation")

    def test_bare_number_range_bullet(self):
        text = mutate(
            "- Pull requests run a light check that stops at the first failure"
            " (tehas-app/tehas-industry#2938)\n",
            "- 147-146 (tehas-app/tehas-industry#2938)\n")
        self.assert_fault(text, "reads as a merge title")

    def test_number_range_inside_bullet_passes(self):
        text = mutate(
            "- The session tests wait up to a minute for a reply, not ten seconds"
            " (tehas-app/tehas-industry#2951)",
            "- The session tests wait for replies on rows 10-20 of the board,"
            " not ten seconds (tehas-app/tehas-industry#2951)")
        rc, err = self.base_run(text)
        self.assertEqual(rc, 0)
        self.assertEqual(err, "")


if __name__ == "__main__":
    unittest.main()
