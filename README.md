# VULCAN

VULCAN is my own custom harness for the RouterXPL-Forge engine. It is written
by me, elb1982az-del — this repository contains my own original code only.

VULCAN is a thin harness: it forwards commands and flags unchanged to the
RouterXPL-Forge engine CLI and prints its JSON output and exit code as-is.

## Requirement: RouterXPL-Forge engine (installed separately)

VULCAN does **not** contain, clone, or redistribute the RouterXPL-Forge engine.
You must install the RouterXPL-Forge engine yourself, separately, first:

- Engine repository: https://github.com/elb1982az-del/elb1982-del
- Credit: the RouterXPL-Forge engine and its EmbedXPL-Forge modules are the
  work of their respective authors (elb1982az-del / RouterXPL-Forge, and the
  EmbedXPL-Forge authors). All credit for the engine belongs to them.

VULCAN expects the engine at:

- `/opt/RouterXPL-Forge/engine/engine_cli.py`
- `/opt/RouterXPL-Forge/.venv/bin/python`

## Usage

```bash
./bin/vulcan --help
./bin/vulcan doctor
./bin/vulcan discover --network 192.168.1.0/24 --timing 4
./bin/vulcan fingerprint --target 192.168.1.10
./bin/vulcan check --module MODULE --target 192.168.1.10 --option KEY=VALUE
./bin/vulcan run --module MODULE --target 192.168.1.10 --confirm VALUE
./bin/vulcan wol --mac aa:bb:cc:dd:ee:ff --network 192.168.1.0/24 --count 3
./bin/vulcan raw <engine args...>
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```
