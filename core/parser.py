"""Small, predictable command-line parser for NEXORA."""
import shlex
from functools import lru_cache


class CommandParseError(ValueError):
    """Raised when a command line contains invalid shell-style quoting."""


@lru_cache(maxsize=1024)
def _parse_cached(line: str) -> tuple[str, ...]:
    """Cache immutable token tuples for recently repeated command lines."""
    if not line.strip():
        return ()
    try:
        return tuple(shlex.split(line, comments=False, posix=True))
    except ValueError as exc:
        raise CommandParseError(f"parse error: {exc}") from exc


def parse_command(line: str) -> list[str]:
    """Parse a command line and return a fresh, caller-owned argument list."""
    if not isinstance(line, str):
        raise TypeError("command line must be text")
    # Return a copy so callers cannot mutate the cached representation.
    return list(_parse_cached(line))


def parser_cache_info():
    """Expose bounded-cache statistics for diagnostics and benchmarks."""
    return _parse_cached.cache_info()


def clear_parser_cache() -> None:
    """Clear cached command lines, mainly for isolated tests/benchmarks."""
    _parse_cached.cache_clear()
