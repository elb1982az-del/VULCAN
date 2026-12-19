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
        self.runner = EngineRun(python=sys.executable, engine_cli=fake_path)

    def invoke(self, argv, fake_exit=0):
        out = io.StringIO()
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"FAKE_EXIT": str(fake_exit)}):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(argv, runner=self.runner)
        return code, out.getvalue(), err.getvalue()

    def test_each_subcommand_forwards_exact_argv(self):
        cases = [
            (["doctor"], ["doctor"]),
            (["allow", "--network", "192.168.1.0/24"], ["allow", "--network", "192.168.1.0/24"]),
            (
                ["discover", "--network", "192.168.1.0/24", "--timing", "5"],
                ["discover", "--network", "192.168.1.0/24", "--timing", "5"],
            ),
            (
                ["fingerprint", "--target", "192.168.1.10"],
                ["fingerprint", "--target", "192.168.1.10"],
            ),
            (
                [
                    "check",
                    "--module",
                    "http_title",
                    "--target",
                    "192.168.1.10",
                    "--port",
                    "80",
                    "--option",
                    "path=/",
                    "--option",
                    "method=GET",
                    "--timeout",
                    "2.5",
                ],
                [
                    "check",
                    "--module",
                    "http_title",
                    "--target",
                    "192.168.1.10",
                    "--port",
                    "80",
                    "--option",
                    "path=/",
                    "--option",
                    "method=GET",
                    "--timeout",
                    "2.5",
                ],
            ),
            (
                [
                    "run",
                    "--module",
                    "telnet_default",
                    "--target",
                    "192.168.1.10",
                    "--confirm",
                    "AUTHORIZED",
                    "--port",
                    "23",
                    "--option",
                    "user=admin",
                    "--option",
                    "password=admin",
                    "--timeout",
                    "3",
                ],
                [
                    "run",
                    "--module",
                    "telnet_default",
                    "--target",
                    "192.168.1.10",
                    "--confirm",
                    "AUTHORIZED",
                    "--port",
                    "23",
                    "--option",
                    "user=admin",
                    "--option",
                    "password=admin",
                    "--timeout",
                    "3",
                ],
            ),
            (
                [
                    "wol",
                    "--mac",
                    "aa:bb:cc:dd:ee:ff",
                    "--network",
                    "192.168.1.0/24",
                    "--count",
                    "4",
                ],
                [
                    "wol",
                    "--mac",
                    "aa:bb:cc:dd:ee:ff",
                    "--network",
                    "192.168.1.0/24",
                    "--count",
                    "4",
                ],
            ),
            (
                ["raw", "discover", "--network", "10.0.0.0/24", "--timing", "2"],
                ["discover", "--network", "10.0.0.0/24", "--timing", "2"],
            ),
            (["raw", "--help"], ["--help"]),
        ]
        for argv, forwarded in cases:
            with self.subTest(command=argv[0]):
                code, stdout, stderr = self.invoke(argv)
                self.assertEqual(code, 0)
                self.assertEqual(stdout, expected_stdout(forwarded))
                self.assertEqual(stderr, "")

    def test_repeated_option_flags_preserved_in_order(self):
        for subcommand, required in (
            ("check", ["--module", "m", "--target", "t"]),
            ("run", ["--module", "m", "--target", "t", "--confirm", "YES"]),
        ):
            with self.subTest(command=subcommand):
                argv = [
                    subcommand,
                    *required,
                    "--option",
                    "first=1",
                    "--option",
                    "second=2",
                    "--option",
                    "third=3",
                ]
                code, stdout, _ = self.invoke(argv)
                self.assertEqual(code, 0)
                payload = json.loads(stdout)
                forwarded = payload["argv"]
                self.assertEqual(forwarded, argv)
                self.assertEqual(
                    [forwarded[i + 1] for i, item in enumerate(forwarded) if item == "--option"],
                    ["first=1", "second=2", "third=3"],
                )

    def test_exit_codes_pass_through(self):
        for fake_exit in (0, 1):
            with self.subTest(exit_code=fake_exit):
                code, stdout, stderr = self.invoke(["doctor"], fake_exit=fake_exit)
                self.assertEqual(code, fake_exit)
                self.assertEqual(stdout, expected_stdout(["doctor"]))
                self.assertEqual(stderr, "")

    def test_stdout_json_printed_unchanged(self):
        argv = ["check", "--module", "m", "--target", "t", "--option", "k=v"]
        code, stdout, _ = self.invoke(argv)
        self.assertEqual(code, 0)
        self.assertEqual(stdout, expected_stdout(argv))

    def test_help_lists_all_subcommands(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            with self.assertRaises(SystemExit) as caught:
                cli.main(["--help"], runner=self.runner)
        self.assertEqual(caught.exception.code, 0)
        help_text = out.getvalue()
        for name in ("doctor", "allow", "discover", "fingerprint", "check", "run", "wol", "raw"):
            self.assertIn(name, help_text)


if __name__ == "__main__":
    unittest.main()
