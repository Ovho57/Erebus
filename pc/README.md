# NEXORA Desktop — v0.2.0

NEXORA is a Linux-inspired desktop environment that runs as an application inside Ubuntu on WSL. It does not replace Windows, modify boot settings, or require administrator access.

## Run in Ubuntu (WSL)

Install the desktop Python components:

```bash
sudo apt update
sudo apt install python3 python3-tk
```

From the repository root, launch the PC edition:

```bash
python3 pc/nexora_desktop.py
```

If you downloaded only the `pc` folder, run:

```bash
python3 nexora_desktop.py
```

## Features

- Full-screen dark desktop with a Linux-inspired top panel and red/yellow/green controls
- NEXORA application windows
- NEXORA Terminal runs real commands through the Ubuntu Bash shell
- NEXORA commands: `help`, `clear`, `date`, `version`, `system`, `files`, `windows`, `refresh`, `open PATH`, `exit`
- Windows Desktop and Public Desktop shortcut discovery from WSL
- Double-click discovered Windows shortcuts to ask Windows to launch the linked app
- Right-click desktop menu to refresh shortcuts or change wallpaper
- Wi-Fi, sound and battery popups that open Windows settings

## Windows integration

The Windows shortcut and system-control features require WSL Windows interop to be enabled. NEXORA uses `cmd.exe`, `wslpath`, and (for battery information) `powershell.exe`. If Windows interop is disabled or blocked, Ubuntu shell features still work, but Windows integration may not.

Windows applications are launched by Windows; NEXORA does not install them. Only shortcuts found in the Windows user Desktop folders and Public Desktop are listed.

## Important limitations

- NEXORA is a user-space desktop application, not a bootable operating system.
- The terminal runs Ubuntu commands, not the Termux `pkg` package manager. Android-only commands and APIs need desktop equivalents and are not all implemented as NEXORA-specific commands yet.
- Wi-Fi and sound are opened in Windows settings because WSL does not directly own the PC's hardware controls.
- Battery information may be unavailable on desktop PCs or systems that do not expose a battery.
- Wallpaper image support depends on Tkinter image support; PNG and GIF are the safest formats.
- This version has not been tested on every WSL/Windows configuration.
