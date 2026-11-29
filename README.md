<div align="center">

# NEXORA OS

**A Linux-inspired command environment, built step by step.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Linux-2E8B57)](#platforms)
[![Version](https://img.shields.io/badge/Version-0.4.0-4169E1)](#)
[![Status](https://img.shields.io/badge/Status-Experimental-orange)](#project-status)

[**Launch web preview**](https://ovho57.github.io/Erebus/) · [**Source code**](https://github.com/Ovho57/Erebus)

</div>

---

## What is NEXORA?

NEXORA is an experimental, Linux-inspired terminal environment. The current mobile edition runs as a Python program inside **Termux**. It brings familiar terminal commands, a NEXORA prompt, a private workspace, and optional access to Android's shared files.

The long-term goal is to grow NEXORA into a more complete desktop environment and, much later, explore a full operating-system distribution.

> **Important:** NEXORA is not currently a bootable operating system, does not replace Android, and does not provide Android root access.

## Features

| Feature | What it offers |
|---|---|
| Familiar commands | Navigate folders, manage files, inspect system information |
| NEXORA shell prompt | Shows your account and current directory |
| Phone storage | Browse shared folders such as Downloads, Documents and DCIM |
| Workspace | A dedicated `~/nexora-home` area |
| Account protection | Local NEXORA account with a salted password hash |
| Network utilities | DNS lookup, connection checks, curl and wget |
| Package shortcuts | Use `go get` to install Termux packages |
| Custom terminal | NEXORA banner, help screen and terminal colours |

## Get started on Android

### 1. Install Termux

Install Termux from a trusted source, such as [F-Droid](https://f-droid.org/packages/com.termux/) or the [official Termux GitHub project](https://github.com/termux/termux-app).

### 2. Install the requirements

Open Termux and run:

```bash
pkg update && pkg upgrade
pkg install python git
```

### 3. Download NEXORA

```bash
git clone https://github.com/Ovho57/Erebus.git
cd Erebus
python nexora.py
```

On first launch, NEXORA asks you to create a local username and password.

### 4. Enable shared phone storage

To let NEXORA browse Android shared storage, exit NEXORA and run this in Termux:

```bash
termux-setup-storage
```

Approve Android's permission request, then start NEXORA again:

```bash
python nexora.py
```

## Browse your phone

Inside NEXORA:

```bash
phone
ls
cd Android
pwd
```

Your prompt follows the current directory. For example:

```text
Ghostod @nexora/Android
╰─>
```

The username shown is the one you created during account setup.

Use `home` to return to NEXORA's own workspace.

### Storage boundaries

- NEXORA can work inside `~/nexora-home` and Android shared storage at `~/storage/shared`.
- Shared storage can include folders such as Downloads, Documents, Pictures and DCIM.
- Android does not grant NEXORA access to other apps' private data through this feature.
- Deleting a file in shared phone storage requires typing `DELETE` to confirm.
- `rm` refuses directories; `rmdir` only removes empty directories.

## Command quick reference

| Area | Commands |
|---|---|
| Navigation | `phone`, `home`, `pwd`, `ls`, `cd` |
| Files | `mkdir`, `touch`, `cat`, `cp`, `mv`, `rm`, `rmdir` |
| Search and text | `tree`, `find`, `stat`, `grep`, `head`, `tail`, `wc`, `sort`, `echo` |
| System | `whoami`, `hostname`, `uname`, `sysinfo`, `date`, `uptime`, `df`, `du`, `free`, `ps`, `env` |
| Network | `ip`, `ping`, `nslookup`, `curl`, `wget` |
| Packages | `go get`, `go list`, `go search`, `go info`, `go update`, `go remove` |
| NEXORA | `help`, `version`, `neofetch`, `nexora`, `color`, `clear`, `exit` |

Type `help` inside NEXORA for usage details.

### A few examples

```bash
phone                 # Open shared phone storage
ls                    # List the current folder
cd Download           # Enter a folder (use its exact name)
cd ..                 # Go up one level
home                  # Return to NEXORA workspace
color b               # Switch terminal text to green
color default         # Restore default terminal colours
```

## Platforms

| Edition | Current state |
|---|---|
| Web preview | Browser-based terminal demonstration |
| Termux | Python terminal running in Android user space |
| Desktop | Planned |
| Full OS distribution | Long-term exploration |

The web preview and Termux edition are separate programs. The browser preview does not execute arbitrary Android or Linux commands on your device.


## Language toolchains

In the Termux edition, use:

```bash
go get languages
```

Choose one or more from the menu (or enter `all`). The menu includes Java, Python, C, C++, JavaScript, HTML, Rust, Go, PHP and Ruby. HTML is markup, so it does not require a compiler package.

Create starter files with the correct extension:

```bash
new python hello
new cpp main
new html index
```

Edit with `nano filename`, then run supported source files with:

```bash
run hello.py
```

The relevant compiler/interpreter must be installed first. HTML files should be opened in a web browser. Toolchain package names and availability can vary with the installed Termux repository.

## Project structure

```text
Erebus/
├── core/                 # New command-engine foundation
├── tests/                # Core tests
├── index.html            # Browser terminal preview
├── nexora.py             # Termux/Linux terminal edition
├── CORE.md               # Command-engine notes
└── README.md             # Project guide
```

## Development

The command engine is being developed separately from the existing Termux command implementation. This lets us migrate commands gradually instead of replacing the working terminal all at once.

Read [CORE.md](CORE.md) for the parser, registry, engine and test information.

Run the current core tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

## Project status

NEXORA is an early experimental project. Some commands depend on Termux, Android permissions, network access or the device's available system information. Features are added and tested incrementally.

**Built in public, one command at a time.**

---

<div align="center">

**NEXORA OS** · [GitHub repository](https://github.com/Ovho57/Erebus) · [Web preview](https://ovho57.github.io/Erebus/)

</div>


## NEXORA Sentinel — Blue Team

Sentinel is the first defensive-security component for the Termux edition. It currently provides local workspace inventory and SHA-256 integrity checks.

```text
sentinel status
sentinel audit
sentinel integrity init
sentinel integrity check
```

- `status` reports the local environment and baseline state.
- `audit` inventories files, executable permissions, and large files.
- `integrity init` saves a local SHA-256 baseline for the NEXORA workspace.
- `integrity check` reports files that changed, appeared, or disappeared since the baseline.

Sentinel is read-only apart from creating or replacing its own baseline file. It is limited to `~/nexora-home`; it does not scan Android private app data, inspect other users' devices, or declare files malicious. Review reported differences before deciding whether they are expected.
