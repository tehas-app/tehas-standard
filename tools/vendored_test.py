#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""The scripts that a repository vendors, and their tests, run in a
folder that holds nothing else of the standard. No network. Run:
python3 -I -m unittest discover -s tools -p '*_test.py'"""

import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import dot_tehas  # noqa: E402


class Vendored(unittest.TestCase):
    def test_each_vendored_test_passes_beside_the_vendored_files_alone(self):
        tests = [name for name in dot_tehas.SCRIPTS if name.endswith("_test.py")]
        self.assertTrue(tests)
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        with tempfile.TemporaryDirectory() as root:
            scripts = pathlib.Path(root, "scripts")
            scripts.mkdir()
            for name in dot_tehas.SCRIPTS:
                shutil.copy(TOOLS / name, scripts / name)
            for name in tests:
                with self.subTest(name):
                    run = subprocess.run([sys.executable, "-I", "scripts/" + name], cwd=root, env=env,
                                         capture_output=True, text=True)
                    self.assertEqual(run.returncode, 0, run.stderr[-2000:])
                    self.assertRegex(run.stderr, r"Ran [1-9]\d* test")


if __name__ == "__main__":
    unittest.main()
