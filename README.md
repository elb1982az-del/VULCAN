# VULCAN

VULCAN is a thin harness that forwards commands and flags unchanged to the
RouterXPL-Forge engine CLI and prints its JSON output and exit code as-is.

## Usage

```bash
./bin/vulcan --help
./bin/vulcan doctor
./bin/vulcan allow --network 192.168.1.0/24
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
