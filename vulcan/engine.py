"""Run the original RouterXPL-Forge engine CLI as a subprocess."""

import subprocess

DEFAULT_PYTHON = "/opt/RouterXPL-Forge/.venv/bin/python"
DEFAULT_ENGINE_CLI = "/opt/RouterXPL-Forge/engine/engine_cli.py"


class EngineRun:
    """Invoke the engine CLI with caller-supplied arguments untouched."""

    def __init__(self, python=DEFAULT_PYTHON, engine_cli=DEFAULT_ENGINE_CLI):
        self.python = python
        self.engine_cli = engine_cli

    def run(self, args):
        argv = [self.python, self.engine_cli, *args]
        result = subprocess.run(argv, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr
