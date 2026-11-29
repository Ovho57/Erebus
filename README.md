# NEXORA OS — Web Terminal Preview

NEXORA is a Linux-inspired operating-system project. This first milestone is a browser-based terminal prototype.

## Run locally

Open `index.html` in a modern browser. No build tools or dependencies are required.

## Commands in v0.1.0

- `help`, `clear`, `nexora`, `version`
- `sysinfo`, `whoami`, `hostname`, `date`, `uptime`
- `pwd`, `ls`, `cd`, `mkdir`, `touch`, `cat`, `echo`
- `color b` (green text), `color default`

The virtual filesystem is stored in browser local storage. It is not the host computer's filesystem. Commands do not execute operating-system processes, and this prototype cannot run Python, C, Bash, or other programs.

## Roadmap

1. Build and test the browser terminal engine.
2. Improve filesystem behavior, command parsing, history, and tests.
3. Reuse the command engine in a desktop application with carefully controlled access to native tools.
4. Explore a Linux-based NEXORA distribution and, later, a NEXORA shell.

## Project principles

- Keep familiar Linux command names at first.
- Add NEXORA-specific commands without breaking compatibility unnecessarily.
- Keep the interface simple, readable, and terminal-first.
- Be explicit about what is simulated versus running on the real host.
