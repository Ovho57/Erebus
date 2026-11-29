<div align="center">

![NEXORA lightning header](https://capsule-render.vercel.app/api?type=venom&color=0:071A2B,35:00BFFF,65:39FFB6,100:071A2B&height=210&section=header&text=NEXORA%20OS&fontSize=56&fontColor=E8FFFF&animation=twinkling&fontAlignY=38&stroke=00D9FF&strokeWidth=2)

[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=16&duration=2800&pause=900&color=62D6A5&center=true&vCenter=true&width=650&lines=A+Linux-inspired+command+environment;Built+step+by+step;Android+%7C+Termux+%7C+Linux)](https://git.io/typing-svg)

**A Linux-inspired command environment, built step by step.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Linux-2E8B57)](#platforms)
[![Version](https://img.shields.io/badge/Version-0.5.1-4169E1)](#)
[![Status](https://img.shields.io/badge/Status-Experimental-orange)](#project-status)

[**Launch web preview**](https://ovho57.github.io/Erebus/) · [**Source code**](https://github.com/Ovho57/Erebus)

[![NEXORA boot sequence](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=14&duration=1800&pause=650&color=62D6A5&center=true&vCenter=true&width=620&lines=%3E+initializing+NEXORA+core...;%3E+loading+terminal+modules...;%3E+checking+workspace...;%3E+system+ready.)](https://github.com/Ovho57/Erebus)

</div>

---

<a id="what-is-nexora"></a>
![ABOUT](https://img.shields.io/badge/01-ABOUT-00BFFF?style=for-the-badge&labelColor=10212B)
## What is NEXORA?

NEXORA is an experimental, Linux-inspired terminal environment. The current mobile edition runs as a Python program inside **Termux**. It brings familiar terminal commands, a NEXORA prompt, a private workspace, and optional access to Android's shared files.

The long-term goal is to grow NEXORA into a more complete desktop environment and, much later, explore a full operating-system distribution.

> **Important:** NEXORA is not currently a bootable operating system, does not replace Android, and does not provide Android root access.

![FEATURES](https://img.shields.io/badge/02-FEATURES-39D98A?style=for-the-badge&labelColor=10212B)
## Features

| Feature | What it offers |
|---|---|
| Familiar commands | Navigate folders, manage files, inspect system information |
| NEXORA shell prompt | Shows your account and current directory |
| Phone storage | Browse shared folders such as Downloads, Documents and DCIM |
| Workspace | A dedicated `~/nexora-home` area |
| Account protection | Local NEXORA account with a salted password hash |
| Developer mode | Password-authenticated developer session using the local NEXORA account |
| Network utilities | DNS lookup, connection checks, curl and wget |
| Package shortcuts | Use `go get` to install Termux packages |
| Custom terminal | NEXORA banner, help screen and terminal colours |

![ANDROID SETUP](https://img.shields.io/badge/03-ANDROID%20SETUP-FFD166?style=for-the-badge&labelColor=10212B)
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

### Live terminal setup walkthrough

Watch the commands being typed into the NEXORA-style terminal, followed by the simulated setup output:

<div align="center">

![NEXORA live terminal setup walkthrough](assets/nexora-live-terminal-setup-slower%283%29.gif)

</div>

This is an animated terminal demonstration, not a recording of a real device. Follow the commands above on your own device.

![PHONE STORAGE](https://img.shields.io/badge/04-PHONE%20STORAGE-7C9CFF?style=for-the-badge&labelColor=10212B)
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

![COMMANDS](https://img.shields.io/badge/05-COMMANDS-C084FC?style=for-the-badge&labelColor=10212B)
## Command quick reference

| Area | Commands |
|---|---|
| Navigation | `phone`, `home`, `pwd`, `ls`, `cd` |
| Files | `mkdir`, `touch`, `cat`, `cp`, `mv`, `rm`, `rmdir` |
| Search and text | `tree`, `find`, `stat`, `grep`, `head`, `tail`, `wc`, `sort`, `echo` |
| System | `whoami`, `hostname`, `uname`, `sysinfo`, `date`, `uptime`, `df`, `du`, `free`, `ps`, `env` |
| Network | `wifi`, `net`, `router`, `ip`, `ping`, `nslookup`, `curl`, `wget` |
| Packages | `go get`, `go list`, `go search`, `go info`, `go update`, `go remove` |
| NEXORA | `help`, `version`, `neofetch`, `nexora`, `color`, `clear`, `exit` |

Type `help` inside NEXORA for usage details.

### Developer mode

Enable an authenticated developer session with the local NEXORA account:

```bash
dev
```

Enter the username and password created on this device. Check the session with `dev status`, or leave it with `dev exit`. This release authenticates against the local NEXORA account only; website sign-in and remote NEXORA HOST access are not connected yet.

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

![PLATFORMS](https://img.shields.io/badge/06-PLATFORMS-00C9A7?style=for-the-badge&labelColor=10212B)
## Platforms

| Edition | Current state |
|---|---|
| Web preview | Browser-based terminal demonstration |
| Termux | Python terminal running in Android user space |
| Desktop | Planned |
| Full OS distribution | Long-term exploration |

The web preview and Termux edition are separate programs. The browser preview does not execute arbitrary Android or Linux commands on your device.


![TOOLCHAINS](https://img.shields.io/badge/07-TOOLCHAINS-FF9F43?style=for-the-badge&labelColor=10212B)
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

![PROJECT STRUCTURE](https://img.shields.io/badge/08-PROJECT%20STRUCTURE-5DADEC?style=for-the-badge&labelColor=10212B)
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

![DEVELOPMENT](https://img.shields.io/badge/09-DEVELOPMENT-39D98A?style=for-the-badge&labelColor=10212B)
## Development

The command engine is being developed separately from the existing Termux command implementation. This lets us migrate commands gradually instead of replacing the working terminal all at once.

Read [CORE.md](CORE.md) for the parser, registry, engine and test information.

Run the current core tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

![PROJECT STATUS](https://img.shields.io/badge/10-PROJECT%20STATUS-FFD166?style=for-the-badge&labelColor=10212B)
## Project status

NEXORA is an early experimental project. Some commands depend on Termux, Android permissions, network access or the device's available system information. Features are added and tested incrementally.

**Built in public, one command at a time.**

---

<div align="center">

![NEXORA footer](https://capsule-render.vercel.app/api?type=waving&color=0:1F6B55,50:123B35,100:101820&height=100&section=footer)

**NEXORA OS** · [GitHub repository](https://github.com/Ovho57/Erebus) · [Web preview](https://ovho57.github.io/Erebus/)

</div>

![NETWORK](https://img.shields.io/badge/11-NETWORK-00BFFF?style=for-the-badge&labelColor=10212B)
## Wi-Fi and network commands

The Termux edition includes local network diagnostics:

```text
wifi help
wifi info
wifi devices
wifi devices count
net help
net status
net internet
net dns example.com
net route
net interfaces
router info
router page
```

`wifi devices` reads the neighbour cache already maintained by Android/Linux. It does not actively scan the network, and it may not show every device connected to the router. SSID details may require the Termux:API app and companion package. Router management pages still require the router's normal login.
