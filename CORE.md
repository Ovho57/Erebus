# NEXORA Core

**Command parsing, registration and execution — the foundation of the NEXORA shell.**

> Status: foundation stage. The current Termux launcher still contains the legacy command dispatcher; migration into this engine is planned in small, tested steps.

## Why this exists

As NEXORA grows, commands need one predictable place to be parsed, registered, found and executed. The core separates those jobs so new commands can be added without turning the terminal into one enormous conditional block.

## Architecture

```text
User input
    |
    v
Parser  ---> argument list
    |
    v
Registry ---> matching command
    |
    v
Engine ---> handler ---> exit code
```

| Component | Responsibility |
|---|---|
| `core.parser` | Splits shell-style input and handles quoted arguments |
| `core.registry` | Registers commands, looks them up and rejects duplicates |
| `core.engine` | Dispatches commands and returns consistent exit codes |
| `tests/test_core.py` | Checks parsing, registration and command execution |

## Example

```python
from core import CommandEngine

engine = CommandEngine()

def greet(args):
    name = args[0] if args else "there"
    print(f"Hello, {name}!")
    return 0

engine.register("hello", greet, "Print a greeting")
engine.execute('hello "NEXORA user"')
```

Output:

```text
Hello, NEXORA user!
```

## Run the tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

## Design principles

- **Predictable:** the same input should parse the same way.
- **Small:** each core module has one clear responsibility.
- **Extensible:** commands can be registered without editing the parser.
- **Contained errors:** handler failures become a command error instead of crashing the shell.
- **Backward-compatible migration:** existing commands stay in place until their replacements pass tests.

## Migration plan

1. Keep the current Termux command dispatcher working.
2. Add adapters for existing command handlers.
3. Move command groups into registered handlers.
4. Add tests for each migrated group.
5. Retire legacy dispatch only after feature parity is verified.

## Current limitation

The core foundation is not yet the engine used by every NEXORA command. It is a separate foundation while the migration is underway. Do not assume that adding a command to the registry automatically makes it available in the current Termux terminal.
