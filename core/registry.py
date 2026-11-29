"""Command registration and lookup."""
from dataclasses import dataclass
from typing import Callable

Handler = Callable[[list[str]], int | None]

@dataclass(frozen=True, slots=True)
class Command:
    name: str
    handler: Handler
    description: str = ""

class CommandRegistry:
    def __init__(self) -> None:
        self._commands: dict[str, Command] = {}

    def register(self, command: Command) -> None:
        name = command.name.strip()
        if not name or any(ch.isspace() for ch in name):
            raise ValueError("command name must be one non-empty word")
        if name in self._commands:
            raise ValueError(f"command already registered: {name}")
        self._commands[name] = command

    def get(self, name: str) -> Command | None:
        return self._commands.get(name)

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._commands))
