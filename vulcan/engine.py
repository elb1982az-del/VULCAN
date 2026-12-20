"""Run the original EmbedXPL-Forge engine CLI as a subprocess."""

import os
import subprocess

ENGINE_ROOT = "/opt/EmbedXPL-Forge"
DEFAULT_PYTHON = os.path.join(ENGINE_ROOT, ".venv", "bin", "python")
DEFAULT_ENTRY = os.path.join(ENGINE_ROOT, "exf.py")


class EngineRun:
    """Invoke the original EmbedXPL-Forge CLI with caller-supplied arguments untouched."""

    def __init__(self, python=DEFAULT_PYTHON, entry=DEFAULT_ENTRY, cwd=ENGINE_ROOT):
        self.python = python
        self.entry = entry
        self.cwd = cwd

    def run(self, args):
        argv = [self.python, self.entry, *args]
        result = subprocess.run(argv, cwd=self.cwd, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr
