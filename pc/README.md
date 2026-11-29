# NEXORA Desktop — v0.1.0

A first Windows-hosted desktop-environment prototype. It runs as a normal application; it does not replace Windows, modify boot settings, or require administrator access.

## Run

1. Install Python 3 for Windows from https://www.python.org/downloads/windows/
2. During installation, enable the Python launcher (`py`). Tkinter is included in most standard Windows Python installations.
3. Download or clone this repository and open the `pc` folder.
4. Double-click `run-nexora.bat`.

You can also run `py -3 nexora_desktop.py` from Command Prompt in this folder.

## Exit

Open NEXORA Terminal and type `go out`. The red top-left circle also exits. The yellow circle minimizes and the green circle toggles fullscreen.

## Included

- Full-screen dark desktop shell
- Linux-inspired top panel and red/yellow/green window controls
- Left-side application dock
- NEXORA Terminal with `help`, `clear`, `date`, `version`, `system`, `files`, and `go out`
- NEXORA workspace folder at `%USERPROFILE%\\NEXORA`
- Basic system information and read-only workspace listing

## Prototype limitations

This is a desktop shell prototype, not a real operating system. The Files view is read-only. Network diagnostics, live CPU/RAM monitoring, movable/resizable application windows, and deeper Windows integrations are planned for later versions.
