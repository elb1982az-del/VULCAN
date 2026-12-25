"""Run the original EmbedXPL-Forge engine CLI as a subprocess."""

import os
import pty
import subprocess

ENGINE_ROOT = os.environ.get("VULCAN_ENGINE_ROOT", "/opt/EmbedXPL-Forge")
DEFAULT_PYTHON = os.path.join(ENGINE_ROOT, ".venv", "bin", "python")
DEFAULT_ENTRY = os.path.join(ENGINE_ROOT, "exf.py")


class EngineRun:
    """Invoke the original EmbedXPL-Forge CLI with caller-supplied arguments untouched."""

    def __init__(self, python=DEFAULT_PYTHON, entry=DEFAULT_ENTRY, cwd=ENGINE_ROOT):
        self.python = python
        self.entry = entry
        self.cwd = cwd

    def argv(self, args):
        return [self.python, self.entry, *args]

    def run(self, args):
        result = subprocess.run(self.argv(args), cwd=self.cwd, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr

    def spawn(self, args):
        """Run attached to a real pseudo-TTY (for the interactive engine shell)."""
        old_cwd = os.getcwd()
        os.chdir(self.cwd)
        try:
            status = pty.spawn(self.argv(args))
        finally:
            os.chdir(old_cwd)
        if hasattr(os, "waitstatus_to_exitcode"):
            return os.waitstatus_to_exitcode(status)
        return 0
