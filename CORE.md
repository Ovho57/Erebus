# NEXORA Core v0.5 foundation

This directory contains the new command-engine foundation. It is deliberately separate from the current Termux command implementation so existing commands are not disrupted during the migration.

## Components

- `core.parser`: shell-style argument parsing with predictable quote errors.
- `core.registry`: command registration, lookup and duplicate protection.
- `core.engine`: command dispatch, exit codes and contained handler errors.
- `tests/test_core.py`: unit tests for parsing, registration and dispatch.

## Run tests

From the repository root:

```sh
python -m unittest discover -s tests -v
```

## Migration rule

Existing Termux commands remain available through the current launcher while each command group is moved into the new engine and tested. The old implementation is not removed until parity tests pass.
