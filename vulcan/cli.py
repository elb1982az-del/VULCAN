"""Command-line interface for the VULCAN engine harness."""

import argparse
import sys

from vulcan.engine import EngineRun


def build_parser():
    parser = argparse.ArgumentParser(
        prog="vulcan",
        description="VULCAN harness for the RouterXPL-Forge engine",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Verify the EmbedXPL engine is importable")

    allow = sub.add_parser("allow", help="Write one lab CIDR to the allowlist")
    allow.add_argument("--network", required=True, help="Private IPv4 CIDR, e.g. 192.168.0.0/24")

    discover = sub.add_parser("discover", help="Discover live devices on a CIDR")
    discover.add_argument("--network", required=True)
    discover.add_argument("--timing", type=int)

    fingerprint = sub.add_parser("fingerprint", help="Fingerprint one host and list modules")
    fingerprint.add_argument("--target", required=True)

    check = sub.add_parser("check", help="Run a safe vulnerability check")
    check.add_argument("--module", required=True)
    check.add_argument("--target", required=True)
    check.add_argument("--port", type=int)
    check.add_argument("--option", action="append", default=[])
    check.add_argument("--timeout", type=float)

    run = sub.add_parser("run", help="Run an exploit against an explicitly authorized target")
    run.add_argument("--module", required=True)
    run.add_argument("--target", required=True)
    run.add_argument("--confirm", required=True)
    run.add_argument("--port", type=int)
    run.add_argument("--option", action="append", default=[])
    run.add_argument("--timeout", type=float)

    wol = sub.add_parser("wol", help="Wake a previously discovered device on the lab network")
    wol.add_argument("--mac", required=True, help="MAC address of the sleeping device")
    wol.add_argument("--network", required=True, help="Lab CIDR the device belongs to")
    wol.add_argument("--count", type=int)

    raw = sub.add_parser("raw", help="Forward arguments straight to the engine CLI", add_help=False)
    raw.add_argument("args", nargs=argparse.REMAINDER)

    return parser


def main(argv=None, runner=None):
    if argv is None:
        argv = sys.argv[1:]
    else:
        argv = list(argv)

    if argv and argv[0] == "raw":
        engine_args = argv[1:]
    else:
        parser = build_parser()
        parser.parse_args(argv)
        engine_args = argv

    if runner is None:
        runner = EngineRun()

    exit_code, stdout, stderr = runner.run(engine_args)
    if stdout:
        sys.stdout.write(stdout)
    if stderr:
        sys.stderr.write(stderr)
    return exit_code
