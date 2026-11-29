"""Cross-platform interactive terminal helpers for NEXORA."""
from __future__ import annotations

import difflib
from pathlib import Path
from typing import Callable, Iterable

try:
    import readline as _readline
except ImportError:
    try:
        import pyreadline3 as _readline
    except ImportError:
        _readline = None

_COMMANDS: tuple[str, ...] = ()
_CWD: Callable[[], Path] = Path.cwd
_HISTORY_FILE: Path | None = None


def configure(history_file: Path, cwd_provider: Callable[[], Path],
              commands: Iterable[str]) -> bool:
    """Enable persistent history and TAB completion when a readline backend exists."""
    global _COMMANDS, _CWD, _HISTORY_FILE
    _COMMANDS = tuple(sorted(set(commands)))
    _CWD = cwd_provider
    _HISTORY_FILE = history_file

    if _readline is None:
        return False

    try:
        history_file.parent.mkdir(parents=True, exist_ok=True)
        if history_file.exists():
            _readline.read_history_file(str(history_file))
        _readline.set_history_length(1000)
        _readline.set_completer(_complete)
        _readline.set_completer_delims(" \t\n")
        _readline.parse_and_bind("tab: complete")
        return True
    except (OSError, AttributeError):
        return False


def save_history() -> None:
    if _readline is None or _HISTORY_FILE is None:
        return
    try:
        _readline.write_history_file(str(_HISTORY_FILE))
    except (OSError, AttributeError):
        pass


def show_history(limit: int = 30) -> None:
    if _readline is None:
        print("Command history is unavailable: no readline support on this Python build.")
        return
    total = _readline.get_current_history_length()
    start = max(1, total - limit + 1)
    for number in range(start, total + 1):
        item = _readline.get_history_item(number)
        if item:
            print(f"{number:>4}  {item}")


def command_suggestion(command: str) -> str | None:
    """Return a likely command when an unknown command is close to a known one."""
    matches = difflib.get_close_matches(command, _COMMANDS, n=1, cutoff=0.62)
    return matches[0] if matches else None


def _complete(text: str, state: int) -> str | None:
    if _readline is None:
        return None
    buffer = _readline.get_line_buffer()
    before = buffer[:_readline.get_endidx()]
    parts = before.split()

    # First word: complete NEXORA commands.
    if not parts or (len(parts) == 1 and not before.endswith(" ")):
        prefix = text.lower()
        options = [name for name in _COMMANDS if name.startswith(prefix)]
    else:
        # Later words: complete names in the current NEXORA directory.
        raw = text
        typed = Path(raw).expanduser()
        parent = typed.parent if str(typed.parent) not in ("", ".") else Path(".")
        prefix = typed.name
        try:
            base = (_CWD() / parent).resolve()
            options = []
            for item in base.iterdir():
                if item.name.startswith(prefix):
                    candidate = str(parent / item.name) if str(parent) != "." else item.name
                    if item.is_dir():
                        candidate += "/"
                    options.append(candidate)
        except (OSError, PermissionError):
            options = []

    options = sorted(set(options))
    return options[state] if state < len(options) else None
