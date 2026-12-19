# BRIEF: VULCAN — our own custom harness for the original RouterXPL-Forge engine

Build ONLY what is listed here. No extra features, no pipelines, no AI, no state files, no approval
prompts, no wrappers around behavior. Our own new code written from scratch; do NOT clone, copy, fork
or install any package. Do NOT modify anything under /opt/RouterXPL-Forge or /opt/EmbedXPL-Forge.

## What VULCAN is

VULCAN is a thin, own-code harness that drives the ORIGINAL, unmodified RouterXPL-Forge engine CLI:

  /opt/RouterXPL-Forge/.venv/bin/python /opt/RouterXPL-Forge/engine/engine_cli.py <command> ...

That engine prints exactly ONE JSON object to stdout and exits 0 (ok) or 1 (error/failure).
VULCAN exposes the SAME commands with the SAME flags and passes the user's arguments through
unchanged, prints the engine's JSON output to stdout unchanged, and exits with the engine's exit code.

## Files (only these)

/opt/vulcan/
  bin/vulcan            executable launcher (chmod +x, #!/usr/bin/env python3, resolves symlinks via
                        os.path.realpath so /usr/local/bin/vulcan works; adds repo root to sys.path)
  vulcan/__init__.py
  vulcan/engine.py      EngineRun: builds argv [python, engine_cli, *args] and runs subprocess.run with
                        the caller's args untouched, returns (exit_code, stdout, stderr). No added flags.
  vulcan/cli.py         argparse CLI with exactly these subcommands/flags (same names as the engine):
                          doctor
                          allow --network CIDR
                          discover --network CIDR [--timing N]
                          fingerprint --target HOST
                          check --module M --target T [--port N] [--option KEY=VALUE ...] [--timeout S]
                          run --module M --target T --confirm VALUE [--port N] [--option KEY=VALUE ...] [--timeout S]
                          wol --mac MAC --network CIDR [--count N]
                        For every subcommand forward the equivalent arguments to engine_cli.py verbatim
                        and print engine stdout; return engine exit code. Also allow an escape hatch:
                          vulcan raw <engine args...>   -> forwards args straight to engine_cli.py
                        --help works.
  tests/                offline unit tests (python3 -m unittest discover -s tests -v) using a fake
                        engine script (fake prints JSON + chosen exit code). Prove: each subcommand
                        forwards the exact argv; --option repeated flags preserved; exit codes pass
                        through; stdout JSON printed unchanged; --help lists all subcommands.
  README.md             short usage.
  .gitignore            __pycache__/, *.pyc

Do NOT create anything else (no state/, no ai.py, no scan command, no gates, no config).

## Acceptance (run these and quote real output)

1. cd /opt/vulcan && python3 -m unittest discover -s tests -v     -> all pass
2. ./bin/vulcan --help                                            -> lists all 8 subcommands
3. ./bin/vulcan doctor                                            -> prints engine doctor JSON, exit 0
4. cd /opt/vulcan && git add -A && git commit -m "VULCAN: own custom harness for RouterXPL-Forge engine"
