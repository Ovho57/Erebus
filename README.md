# NEXORA OS — Termux edition

NEXORA is an experimental Python user-space terminal environment for Android (Termux) and Linux. It is not a bootable operating system or a replacement for Android/Linux.

## Install on Android with Termux

Install Termux from a trusted source such as F-Droid or the official Termux GitHub project. Then run:

```sh
pkg update && pkg upgrade
pkg install python git
git clone https://github.com/Ovho57/Erebus.git
cd Erebus
termux-setup-storage
# Allow Termux to access shared storage when Android asks
python nexora.py
```

You can also download the repository ZIP from:
https://github.com/Ovho57/Erebus/archive/refs/heads/main.zip

Extract it, enter the extracted folder, and run `python nexora.py`.

## Commands

- Files: `phone home ls pwd cd mkdir touch cat cp mv rm rmdir tree find stat`
- Text: `echo grep head tail wc sort`
- System: `whoami hostname uname sysinfo date uptime df du free ps env`
- Network: `ip ping nslookup curl wget`
- NEXORA: `help version nexora clear color exit`

## Important safety and platform notes

- File commands can access `~/nexora-home` and Android shared storage at `~/storage/shared` after you run `termux-setup-storage` and grant permission.
- This exposes shared folders such as Downloads, Documents and Pictures, not other apps’ private data.
- Deleting a file in phone shared storage requires typing `DELETE` at the confirmation prompt. `rm` still refuses directories.
- `rm` refuses directories; use `rmdir` for empty directories.
- `ping` currently checks TCP port 443 reachability; it is not an ICMP ping.
- `ip` displays hostname/address information, not all Android network interfaces.
- `curl` prints up to 5,000 characters; `wget` saves up to 2 MB to the NEXORA workspace.
- Some system information depends on Android permissions and available `/proc` entries.
- The browser preview and Termux edition are separate runtimes. This Python version is the one to test in Termux.

## Project

Repository: https://github.com/Ovho57/Erebus
Web preview: https://ovho57.github.io/Erebus/
