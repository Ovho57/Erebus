"""Small, predictable command-line parser for NEXORA."""
import shlex

class CommandParseError(ValueError):
    pass

def parse_command(line: str) -> list[str]:
    """Split one command line using shell-style quoting, without executing it."""
    if not isinstance(line, str):
        raise TypeError("command line must be text")
    if not line.strip():
        return []
    try:
        return shlex.split(line, comments=False, posix=True)
    except ValueError as exc:
        raise CommandParseError(f"parse error: {exc}") from exc
