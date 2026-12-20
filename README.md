# VULCAN

VULCAN is my own custom harness for the EmbedXPL-Forge engine. It is written
by me, elb1982az-del — this repository contains my own original code only.

VULCAN is a thin harness: it forwards arguments unchanged to the original
EmbedXPL-Forge engine CLI (`exf.py`) and prints its output and exit code as-is.

## Requirement: original EmbedXPL-Forge engine (installed separately)

VULCAN does **not** contain, clone, or redistribute the EmbedXPL-Forge engine.
You must install the original EmbedXPL-Forge engine yourself, separately, first:

- Engine repository: https://github.com/Zeeeepa/EmbedXPL-Forge
- Credit: EmbedXPL-Forge and all of its modules are the work of its authors
  (Zeeeepa / EmbedXPL-Forge). All credit for the engine belongs to them.

VULCAN expects the original engine at:

- `/opt/EmbedXPL-Forge/exf.py`
- `/opt/EmbedXPL-Forge/.venv/bin/python`

## Usage

```bash
vulcan --help
vulcan -m <module> -s "<option> <value>"
vulcan -m <module> -s "target 192.168.1.10" -s "port 80"
vulcan -T targets.txt
vulcan --infra ot --context ics --target 192.168.1.0/24
```

All flags are the original EmbedXPL-Forge CLI flags, passed through unchanged.

## Tests

```bash
python3 -m unittest discover -s tests -v
```
