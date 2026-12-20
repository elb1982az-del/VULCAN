"""Offline unit tests for the VULCAN harness using a fake engine script."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from vulcan import cli
from vulcan.engine import EngineRun


FAKE_ENGINE = """#!/usr/bin/env python3
import json
import os
import sys

payload = {"argv": sys.argv[1:], "engine": "fake"}
sys.stdout.write(json.dumps(payload, separators=(",", ":")) + "\\n")
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
"""


def expected_stdout(argv):
    return json.dumps({"argv": argv, "engine": "fake"}, separators=(",", ":")) + "\n"


class VulcanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        fake_path = os.path.join(self.tmp.name, "fake_engine.py")
        with open(fake_path, "w", encoding="utf-8") as handle:
            handle.write(FAKE_ENGINE)
        self.runner = EngineRun(python=sys.executable, entry=fake_path, cwd=self.tmp.name)

    def invoke(self, argv, fake_exit=0):
        out = io.StringIO()
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"FAKE_EXIT": str(fake_exit)}):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(argv, runner=self.runner)
        return code, out.getvalue(), err.getvalue()

    def test_forwards_exact_argv(self):
        cases = [
            ["-m", "exploits/routers/dlink/dir_645_password_disclosure"],
            ["-m", "scanners/autopwn", "-s", "target 192.168.1.10"],
            ["-s", "target 10.0.0.1", "-s", "port 80", "-s", "verbosity 1"],
            ["-T", "/tmp/targets.txt"],
            ["--infra", "ot", "--context", "ics", "--target", "192.168.1.0/24"],
            ["--help"],
        ]
        for argv in cases:
            with self.subTest(argv=argv):
                code, stdout, stderr = self.invoke(argv)
                self.assertEqual(code, 0)
                self.assertEqual(stdout, expected_stdout(argv))
                self.assertEqual(stderr, "")

    def test_repeated_option_flags_preserved_in_order(self):
        argv = ["-m", "m", "-s", "first 1", "-s", "second 2", "-s", "third 3"]
        code, stdout, _ = self.invoke(argv)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout)["argv"], argv)

    def test_exit_codes_pass_through(self):
        for fake_exit in (0, 1, 2):
            with self.subTest(exit_code=fake_exit):
                code, stdout, stderr = self.invoke(["-m", "m"], fake_exit=fake_exit)
                self.assertEqual(code, fake_exit)
                self.assertEqual(stdout, expected_stdout(["-m", "m"]))
                self.assertEqual(stderr, "")

    def test_stdout_printed_unchanged(self):
        argv = ["-m", "m", "-s", "target 192.168.1.10"]
        code, stdout, _ = self.invoke(argv)
        self.assertEqual(code, 0)
        self.assertEqual(stdout, expected_stdout(argv))

    def test_no_args_spawns_interactive_pty(self):
        class Stub:
            def __init__(self):
                self.spawned = None

            def spawn(self, args):
                self.spawned = list(args)
                return 7

            def run(self, args):
                raise AssertionError("run must not be used for interactive launch")

        stub = Stub()
        code = cli.main([], runner=stub)
        self.assertEqual(code, 7)
        self.assertEqual(stub.spawned, [])

    def test_no_added_flags(self):
        argv = ["-m", "scanners/autopwn"]
        code, stdout, _ = self.invoke(argv)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout)["argv"], argv)


if __name__ == "__main__":
    unittest.main()
