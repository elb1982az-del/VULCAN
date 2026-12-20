"""Command-line interface for the VULCAN harness."""

import sys

from vulcan.engine import EngineRun


def main(argv=None, runner=None):
    if argv is None:
        argv = sys.argv[1:]
    else:
        argv = list(argv)

    if runner is None:
        runner = EngineRun()

    if not argv:
        return runner.spawn(argv)

    exit_code, stdout, stderr = runner.run(argv)
    if stdout:
        sys.stdout.write(stdout)
    if stderr:
        sys.stderr.write(stderr)
    return exit_code
