#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""The standard's own library of checks, std5/checks/: what its patterns
count. These tests stay here; a repository vendors those of the script alone
(architecture_test.py). No network. Run:
python3 -I -m unittest discover -s tools -p '*_test.py'"""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import architecture  # noqa: E402
import dot_tehas  # noqa: E402


class Vendored(unittest.TestCase):
    """What a repository vendors passes the checks that it runs over its own scripts."""

    def test_no_type_check_is_switched_off(self):
        # The widest form in which a part writes `py-escape` (R12): it counts the word in a docstring too.
        check = {"id": "py-escape", "pattern": r"#\s*type:\s*ignore|\bAny\b", "comment": "#", "files": ["**"]}
        here = os.path.dirname(os.path.abspath(__file__))
        for name in dot_tehas.SCRIPTS:
            with self.subTest(name=name), open(os.path.join(here, name), encoding="utf-8") as f:
                text = f.read()
                self.assertEqual(architecture.count(check, [name], lambda _: text), [])
        self.assertEqual(len(architecture.count(check, ["a.py"], lambda _: "x: Any = 1\n")), 1)


class GhJson(unittest.TestCase):
    """std5's `github-rest` counts `--json` as an argument of gh alone."""

    def counted(self, text):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "..", "std5", "checks", "rust.toml"), "rb") as f:
            check = next(c for c in architecture.tomllib.load(f)["check"] if c["id"] == "github-rest")
        return [n for _, n, _ in architecture.count({**check, "files": ["**"]}, ["a.rs"], lambda _: text)]

    def test_the_flag_of_gh_counts_in_each_form(self):
        for text in (
            'gh(&["pr", "list", "--json", "number,title"])',
            '.ask(&["repo", "view", url, "--json", "url"], None)',
            '"pr", "view", "--json=number,title"',
            'words(&["issue", "list", "--json", &fields, "--limit", "9"])',
            'gh(&["issue", "view", "--json", ISSUE_FIELDS])',
            'vec!["--json".to_owned(), "state".to_owned()]',
            "subprocess.run(['gh', 'pr', 'view', '--json', 'body'])",
            "['--json=files']",
            'Command::new("gh").args(["pr", "list"]).arg("--json").arg("number,title")',
            'cmd.arg("--json").arg(&fields)',
            'gh(&["repo", "view", "--json", "nameWithOwner"])',
        ):
            with self.subTest(text=text):
                self.assertEqual(self.counted(text + "\n"), [1])

    def test_fields_on_the_next_line_count_once(self):
        for text in (
            '&[\n    "--json",\n    "state",\n]\n',
            '&[\n    "--json",\n    &fields,\n]\n',
            '&[\n    "--json",\n    lane::FIELDS,\n]\n',
            '&[\n    "--json",\n    "number,headRefName",\n]\n',
            'vec![\n    "--json".to_string(),\n    "number,title".to_string(),\n]\n',
            "[\n    '--json',\n    'number,title',\n]\n",
            'cmd\n    .arg("--json")\n    .arg("number,title")\n',
            '&[\r\n    "--json",\r\n    "state",\r\n]\r\n',
            'cmd\r\n    .arg("--json")\r\n    .arg("number,title")\r\n',
        ):
            with self.subTest(text=text):
                self.assertEqual(self.counted(text), [2])

    def test_the_flag_of_another_program_does_not(self):
        for text in (
            '["requires", "--json"] => {',
            'let o = run(&["requires", "--json"]);',
            'for wrong in [&["requires"][..], &["requires", "--json", "x"]] {',
            'words(&["drain", "--wait", &seconds.to_string(), "--json"])',
            'out.push("--json".to_owned());',
            '["history", "--json", "--after", cursor]',
            '["--json", "--to", to] => (to, true),',
            '["usage", "--json", project],',
            'pub const JSON: &str = "--json";',
            '&[\n    "status",\n    "--json",\n]',
            '&[\n    "--json",\n    "--issue",\n    n,\n]',
            "p.add_argument('--json', action='store_true')",
            'vec!["view", "7", "--json=yes"]',
            "'--json=true'",
            'cmd.arg("--json").arg("--wait")',
            'cmd\n    .arg("--json")\n    .output()',
        ):
            with self.subTest(text=text):
                self.assertEqual(self.counted(text + "\n"), [])

    def test_a_flag_and_the_line_after_it_count_once_and_other_lines_each(self):
        text = "// api.github.com\nx.mergedAt\n\n  y.closedAt; z.closedAt\nplain\nrepos/{a}\n"
        self.assertEqual(self.counted(text), [2, 4, 6])
        self.assertEqual(self.counted('&[\n    "--json",\n    x.mergedAt,\n    y.mergedAt,\n]\n'), [2, 4])
        self.assertEqual(self.counted("x.mergedAt"), [1], "a last line without its end")


if __name__ == "__main__":
    unittest.main()
