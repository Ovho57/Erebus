"""Small terminal code editor for NEXORA (curses-based, standard library only)."""
from __future__ import annotations

import curses
import keyword
import re
from pathlib import Path

KEYWORDS = {
    ".py": sorted(set(keyword.kwlist + ["print", "self", "True", "False", "None"])),
    ".js": "async await break case catch class const continue debugger default delete do else export extends false finally for from function if import in instanceof let new null of return static super switch this throw true try typeof var void while".split(),
    ".html": "html head body title meta link script style div span p h1 h2 h3 a img button input form section main footer header".split(),
    ".css": "color background display flex grid margin padding border width height position font-size".split(),
    ".c": "auto break case char const continue default do double else enum extern float for goto if int long register return short signed sizeof static struct switch typedef union unsigned void volatile while printf scanf".split(),
    ".h": "auto break case char const continue default do double else enum extern float for goto if int long register return short signed sizeof static struct switch typedef union unsigned void volatile while printf scanf".split(),
    ".cpp": "alignas auto bool break case catch char class const constexpr continue default delete do double else enum explicit export extern false float for friend if inline int long namespace new nullptr private protected public return short signed sizeof static struct switch template this throw true try typedef typename union unsigned using virtual void volatile while cout cin std".split(),
    ".java": "abstract boolean break byte case catch char class const continue default do double else enum extends final finally float for if implements import instanceof int interface long native new package private protected public return short static strictfp super switch synchronized this throw throws transient try void volatile while".split(),
    ".rs": "as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type union unsafe use where while".split(),
    ".go": "break case chan const continue default defer else fallthrough for func go goto if import interface map package range return select struct switch type var".split(),
}

PAIRS = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"}

def _complete(line: str, cursor: int, suffix: str) -> str | None:
    match = re.search(r"[A-Za-z_][A-Za-z0-9_]*$", line[:cursor])
    if not match:
        return None
    word = match.group(0)
    choices = [item for item in KEYWORDS.get(suffix.lower(), []) if item.startswith(word) and item != word]
    return min(choices, key=lambda item: (len(item), item)) if choices else None

def edit_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        original = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        original = []
    except UnicodeError as exc:
        raise ValueError(f"Cannot edit non-text file: {exc}") from exc
    lines = original[:] or [""]
    y = x = top = 0
    dirty = False
    message = "Ctrl-S save | Ctrl-Q quit | Tab complete / indent"
    suffix = path.suffix

    def draw(stdscr):
        nonlocal y, x, top, dirty, message, lines
        curses.curs_set(1)
        curses.start_color()
        curses.use_default_colors()
        try:
            curses.init_pair(1, curses.COLOR_CYAN, -1)
            curses.init_pair(2, curses.COLOR_GREEN, -1)
            curses.init_pair(3, curses.COLOR_YELLOW, -1)
            curses.init_pair(4, curses.COLOR_MAGENTA, -1)
        except curses.error:
            pass
        while True:
            height, width = stdscr.getmaxyx()
            text_height = max(1, height - 2)
            if y < top: top = y
            if y >= top + text_height: top = y - text_height + 1
            stdscr.erase()
            for row in range(text_height):
                index = top + row
                if index >= len(lines): break
                content = lines[index]
                try:
                    stdscr.addstr(row, 0, f"{index+1:>4} ", curses.color_pair(1))
                    _draw_line(stdscr, row, 5, content, suffix, width - 5)
                except curses.error:
                    pass
            status = f" {path.name}{' *' if dirty else ''}  Ln {y+1}, Col {x+1} "
            try:
                stdscr.attron(curses.A_REVERSE)
                stdscr.addnstr(height-2, 0, status.ljust(width), width)
                stdscr.attroff(curses.A_REVERSE)
                stdscr.addnstr(height-1, 0, message.ljust(width), width)
            except curses.error:
                pass
            try:
                stdscr.move(y-top, min(width-1, x+5))
            except curses.error:
                pass
            stdscr.refresh()
            key = stdscr.get_wch()
            message = "Ctrl-S save | Ctrl-Q quit | Tab complete / indent"
            if key == "\x13":
                path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")
                dirty = False
                message = f"Saved {path.name}"
            elif key == "\x11":
                if dirty:
                    message = "Unsaved changes: Ctrl-S to save, Ctrl-Q again to discard"
                    dirty = False
                    continue
                break
            elif key in (curses.KEY_UP,):
                y = max(0, y-1); x = min(x, len(lines[y]))
            elif key in (curses.KEY_DOWN,):
                y = min(len(lines)-1, y+1); x = min(x, len(lines[y]))
            elif key == curses.KEY_LEFT:
                if x: x -= 1
                elif y: y -= 1; x = len(lines[y])
            elif key == curses.KEY_RIGHT:
                if x < len(lines[y]): x += 1
                elif y < len(lines)-1: y += 1; x = 0
            elif key == curses.KEY_HOME: x = 0
            elif key == curses.KEY_END: x = len(lines[y])
            elif key in (curses.KEY_BACKSPACE, "\x7f", "\b"):
                if x: lines[y] = lines[y][:x-1] + lines[y][x:]; x -= 1; dirty = True
                elif y: x = len(lines[y-1]); lines[y-1] += lines[y]; del lines[y]; y -= 1; dirty = True
            elif key in ("\n", "\r", curses.KEY_ENTER):
                current = lines[y]
                indent = re.match(r"\s*", current).group(0)
                if current[:x].rstrip().endswith(("{", ":", "[")):
                    indent += "    "
                lines[y:y+1] = [current[:x], indent + current[x:]]
                y += 1; x = len(indent); dirty = True
            elif key == "\t":
                suggestion = _complete(lines[y], x, suffix)
                if suggestion:
                    match = re.search(r"[A-Za-z_][A-Za-z0-9_]*$", lines[y][:x])
                    start = match.start()
                    lines[y] = lines[y][:start] + suggestion + lines[y][x:]
                    x = start + len(suggestion)
                    message = f"Completed: {suggestion}"
                else:
                    lines[y] = lines[y][:x] + "    " + lines[y][x:]; x += 4
                dirty = True
            elif key in PAIRS:
                closing = PAIRS[key]
                lines[y] = lines[y][:x] + key + closing + lines[y][x:]
                x += 1; dirty = True
            elif isinstance(key, str) and key.isprintable() and len(key) == 1:
                lines[y] = lines[y][:x] + key + lines[y][x:]; x += 1; dirty = True
    curses.wrapper(draw)

def _draw_line(stdscr, row, col, content, suffix, max_width):
    tokens = re.finditer(r"(#.*$|//.*$|&lt;/?[A-Za-z][^&gt;]*&gt;|</?[A-Za-z][^>]*>|\b[A-Za-z_][A-Za-z0-9_]*\b|\b\d+\b|\"[^\"]*\"|'[^']*')", content)
    position = 0
    for token in tokens:
        if token.start() > position:
            stdscr.addnstr(row, col + position, content[position:token.start()], max(0, max_width-position))
        value = token.group(0)
        if value.startswith(("#", "//")): style = curses.color_pair(2)
        elif value.startswith(('"', "'")) or value[0].isdigit(): style = curses.color_pair(3)
        elif value.startswith("<"): style = curses.color_pair(4)
        elif value in KEYWORDS.get(suffix.lower(), []): style = curses.color_pair(4)
        else: style = curses.A_NORMAL
        stdscr.addnstr(row, col + token.start(), value, max(0, max_width-token.start()), style)
        position = token.end()
    if position < len(content):
        stdscr.addnstr(row, col + position, content[position:], max(0, max_width-position))
