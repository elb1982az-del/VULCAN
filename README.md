# VULCAN

VULCAN is my own custom harness for the EmbedXPL-Forge engine. It is written
by me, elb1982az-del — this repository contains my own original code only.

VULCAN is a thin harness: it forwards arguments unchanged to the original
EmbedXPL-Forge engine CLI (`exf.py`) and prints its output and exit code as-is.

## Quick start (one command)

```bash
git clone https://github.com/elb1982az-del/VULCAN.git
cd VULCAN
./scripts/install.sh --demo
```

That one command:

1. checks the original EmbedXPL-Forge engine at `/opt/EmbedXPL-Forge` (override
   with `VULCAN_ENGINE_ROOT`). The engine is installed separately and never
   bundled here; if it is missing the script tells you what is needed;
2. links the `vulcan` launcher into `/usr/local/bin` (or `~/.local/bin`);
3. starts a tiny loopback-only practice login on `127.0.0.1` with username
   `admin` / password `admin` (made-up lab credentials, nothing external);
4. runs `vulcan -m creds/generic/http_basic_digest_default` against it and
   prints the real result — e.g. 188 rejected + 1 success in ~1.8 seconds,
   `admin:admin` found, `401 -> 200`;
5. stops the practice login again and reports `DEMO RESULT: ...`.

Authorised lab only: run this on a machine you own or have written permission
to test.

### Install only / re-run the demo

```bash
./scripts/install.sh          # install + check engine, no demo
./scripts/demo.sh             # run the local demo again
make install                  # same as install.sh
make demo                     # same as demo.sh
make test                     # unit tests
```

Engine folder override: `VULCAN_ENGINE_ROOT=/path ./scripts/install.sh`.
If you have an engine source URL, set `VULCAN_ENGINE_REPO=<url>` and the script
will clone it and build its `.venv` for you.

## Requirement: original EmbedXPL-Forge engine (installed separately)

VULCAN does **not** contain, clone, or redistribute the EmbedXPL-Forge engine.
You must install the original EmbedXPL-Forge engine yourself, separately, first:

- Engine repository: https://github.com/Zeeeepa/EmbedXPL-Forge
- Credit: EmbedXPL-Forge and all of its modules are the work of its authors
  (Zeeeepa / EmbedXPL-Forge). All credit for the engine belongs to them.

VULCAN expects the original engine at:

- `/opt/EmbedXPL-Forge/exf.py`
- `/opt/EmbedXPL-Forge/.venv/bin/python`

`./scripts/install.sh` sets this up automatically if it is missing.

## Usage

```bash
vulcan --help
vulcan -m <module> -s "<option> <value>"
vulcan -m <module> -s "target <target-ip>" -s "port 80"
vulcan -T targets.txt
vulcan --infra ot --context ics --target 192.168.1.0/24
```

All flags are the original EmbedXPL-Forge CLI flags, passed through unchanged.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Demo lab files

- `demo/lab_server.py` — loopback-only HTTP Basic practice login (`admin:admin`, made-up lab credentials).
- `scripts/demo.sh` — starts the lab, runs the default-creds module, prints the real result, stops the lab.
- `scripts/install.sh` — one-command install; `--demo` also runs the demo.
