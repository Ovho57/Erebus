"""NEXORA command execution engine."""
from collections.abc import Callable
from .parser import CommandParseError, parse_command
from .registry import Command, CommandRegistry

class CommandEngine:
    def __init__(self, *, on_error: Callable[[str], None] | None = None) -> None:
        self.registry = CommandRegistry()
        self.on_error = on_error or (lambda message: print(message))

    def register(self, name: str, handler: Callable[[list[str]], int | None], description: str = "") -> None:
        self.registry.register(Command(name=name, handler=handler, description=description))

    def execute(self, line: str) -> int:
        try:
            argv = parse_command(line)
        except CommandParseError as exc:
            self.on_error(str(exc))
            return 2
        if not argv:
            return 0
        command = self.registry.get(argv[0])
        if command is None:
            self.on_error(f"{argv[0]}: command not found")
            return 127
        try:
            result = command.handler(argv[1:])
            return 0 if result is None else int(result)
        except Exception as exc:
            self.on_error(f"{argv[0]}: {exc}")
            return 1
