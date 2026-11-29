#!/usr/bin/env python3
"""NEXORA OS terminal preview for Termux/Linux. Files are sandboxed in ~/nexora-home."""
from __future__ import annotations
import os, sys, shlex, shutil, socket, time, platform, subprocess, re, urllib.request, urllib.error, urllib.parse, hashlib, secrets, json, getpass
from pathlib import Path
from datetime import datetime
from core.editor import edit_file
from core.network import run_wifi, run_net, run_router
from core.smart_terminal import configure as configure_smart_terminal, command_suggestion, save_history, show_history

VERSION = "0.5.1"
HOME = Path.home() / "nexora-home"
HOME.mkdir(parents=True, exist_ok=True)
PHONE_STORAGE = Path.home() / "storage" / "shared"
cwd = HOME
started = time.monotonic()
GREEN = False
ROOT_MODE = False
DEV_MODE = False
USERNAME = "user"
AUTH_FILE = HOME / ".nexora_account.json"

def paint(s, code):
    if not sys.stdout.isatty():
        return s
    reset = "32" if GREEN else "0"
    return f"\033[{code}m{s}\033[{reset}m"

def prompt():
    identity = "root" if ROOT_MODE else USERNAME
    current = cwd.resolve()
    phone_root = PHONE_STORAGE.resolve()
    home_root = HOME.resolve()

    if current == phone_root or phone_root in current.parents:
        relative = current.relative_to(phone_root)
        shown = "/" + relative.as_posix() if relative.parts else "/"
    elif current == home_root or home_root in current.parents:
        relative = current.relative_to(home_root)
        shown = "/home" + ("/" + relative.as_posix() if relative.parts else "")
    else:
        shown = "/"

    host = paint("nexora", "94" if not GREEN else "92")
    arrow = paint("╰─>", "94" if not GREEN else "92")
    return f"{identity} @{host}{shown}\n{arrow} "

def safe_path(raw):
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = cwd / p
    p = p.resolve(strict=False)
    allowed_roots = (HOME.resolve(), PHONE_STORAGE.resolve())
    if not any(p == root or root in p.parents for root in allowed_roots):
        raise ValueError(
            "Access is limited to ~/nexora-home and Android shared storage "
            "(~/storage/shared)."
        )
    return p

def in_phone_storage(path):
    root = PHONE_STORAGE.resolve()
    path = path.resolve(strict=False)
    return path == root or root in path.parents

def fmt_size(n):
    for unit in ("B","KB","MB","GB","TB"):
        if n < 1024 or unit == "TB": return f"{n:.1f} {unit}"
        n /= 1024

def banner():
    art = r"""
███╗   ██╗
████╗  ██║
██╔██╗ ██║
██║╚██╗██║
██║ ╚████║
╚═╝  ╚═══╝
"""
    print(paint(art, "94"))
    print(paint("N E X O R A", "94") + f"  OS v{VERSION}")

def neofetch():
    try:
        mem = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, value = line.split(":", 1)
            mem[key] = int(value.strip().split()[0]) * 1024
        total = mem.get("MemTotal", 0)
        available = mem.get("MemAvailable", mem.get("MemFree", 0))
        memory = f"{fmt_size(total - available)} / {fmt_size(total)}" if total else "Unavailable"
    except (OSError, ValueError):
        memory = "Unavailable"

    try:
        disk = shutil.disk_usage(HOME)
        storage = f"{fmt_size(disk.used)} / {fmt_size(disk.total)}"
    except OSError:
        storage = "Unavailable"

    logo = [
        "      _   _",
        "     | \\ | |",
        "  ___|  \\| |",
        " / _ \\ |\\  |",
        "|  __/ | \\ |",
        " \\___|_|  \\_|",
        "",
        "",
        "",
    ]
    info = [
        paint(f"{USERNAME}@nexora", "1;94"),
        "----------------",
        f"OS       : {platform.system()} {platform.release()}",
        f"Machine  : {platform.machine()}",
        f"Python   : {platform.python_version()}",
        f"CPU cores: {os.cpu_count() or 'Unknown'}",
        f"Memory   : {memory}",
        f"Storage  : {storage}",
        f"Shell    : NEXORA {VERSION}",
    ]
    print()
    for left, right in zip(logo, info):
        print(paint(left.ljust(20), "94") + "  " + right)
    print()

def help_text():
    rows = [
        ("FILES", "ls [path]", "List files and folders"),
        ("", "phone", "Open Android shared storage (after permission setup)"),
        ("", "home", "Return to the NEXORA workspace"),
        ("", "pwd", "Show current directory"),
        ("", "cd [dir]", "Change directory"),
        ("", "mkdir DIR", "Create a directory"),
        ("", "touch FILE", "Create an empty file"),
        ("", "cat FILE", "Display file contents"),
        ("", "cp SRC DEST", "Copy a file or directory"),
        ("", "mv SRC DEST", "Move or rename"),
        ("", "rm FILE", "Remove a file"),
        ("", "rmdir DIR", "Remove an empty directory"),
        ("", "tree [path]", "Show directory tree"),
        ("", "find PATH NAME", "Find matching names"),
        ("", "stat PATH", "Show file information"),
        ("TEXT", "echo TEXT", "Print text"),
        ("", "grep PATTERN FILE", "Search lines in a file"),
        ("", "head / tail FILE", "Show first or last 10 lines"),
        ("", "wc / sort FILE", "Count or sort lines"),
        ("SMART TERMINAL", "history", "Show recent commands; use arrow keys to recall"),
        ("SYSTEM", "whoami / hostname", "Show user or device name"),
        ("", "uname / sysinfo", "Show system information"),
        ("", "date / uptime", "Show date or session uptime"),
        ("", "df / du", "Show disk usage"),
        ("", "free / ps / env", "Memory, processes, environment"),
        ("PACKAGES", "go get languages", "Choose from 10 language toolchains"),
        ("", "go get PACKAGE", "Install a Termux package"),
        ("", "new LANGUAGE NAME", "Create a file with the correct extension"),
        ("", "run FILE", "Run a supported source file"),
        ("", "edit FILE", "Open the NEXORA terminal code editor"),
        ("", "go list", "List installed packages"),
        ("", "go search NAME", "Search available packages"),
        ("", "go info PACKAGE", "Show package details"),
        ("", "go update", "Update package lists and installed packages"),
        ("", "go remove PACKAGE", "Remove an installed package"),
        ("NETWORK", "wifi scan", "Scan nearby Wi-Fi access points"),
        ("", "wifi help", "Show Wi-Fi information and network commands"),
        ("", "net help", "Show network diagnostics commands"),
        ("", "router help", "Show router gateway information"),
        ("", "ip", "Show network address information"),
        ("", "ping HOST", "Check HTTPS connectivity (TCP 443)"),
        ("", "nslookup HOST", "Look up a hostname"),
        ("", "curl URL", "Display a web response"),
        ("", "wget URL", "Download into workspace"),
        ("DEVELOPER", "dev", "Authenticate and enter NEXORA Dev Mode"),
        ("", "dev status", "Show developer-mode authentication status"),
        ("", "dev exit", "Leave developer mode"),
        ("ACCESS", "su", "Enter NEXORA root mode (password required)"),
        ("", "passwd USERNAME", "Change a NEXORA password (root only)"),
        ("NEXORA", "neofetch", "Show NEXORA system summary in logo layout"),
        ("", "nexora", "Show NEXORA banner"),
        ("", "version", "Show version"),
        ("", "color b", "Switch terminal text to green"),
        ("", "color default", "Restore default colours"),
        ("", "clear", "Clear the console"),
        ("", "help", "Show this command reference"),
        ("", "exit", "Close NEXORA"),
    ]
    widths = (10, 22, 39)
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    def row(values):
        return "| " + " | ".join(str(v)[:w].ljust(w) for v, w in zip(values, widths)) + " |"
    print(paint("NEXORA OS - COMMAND REFERENCE", "1;94"))
    print(line)
    print(paint(row(("GROUP", "COMMAND", "DESCRIPTION")), "1"))
    print(line)
    previous_group = rows[0][0]
    for group, command, description in rows:
        if group and group != previous_group:
            print(line)
        print(row((group, command, description)))
        if group:
            previous_group = group
    print(line)
    print("File access: ~/nexora-home and Android shared storage (~/storage/shared).")
    print("Run termux-setup-storage in Termux first to grant shared-storage access.")
    print("Note: 'ping' performs a TCP/443 check, not ICMP ping.")

def password_hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 300000).hex()

def setup_or_load_account():
    global USERNAME
    if AUTH_FILE.exists():
        try:
            account = json.loads(AUTH_FILE.read_text())
            USERNAME = account["username"]
            return account
        except (OSError, ValueError, KeyError):
            print("Account file is damaged. Cannot continue safely.")
            raise SystemExit(1)
    print("\nFirst launch: create your NEXORA account.")
    while True:
        username = input("Choose username: ").strip()
        if username and len(username) <= 32 and all(ch.isalnum() or ch in "_-" for ch in username):
            break
        print("Use 1-32 letters, numbers, underscores or hyphens.")
    while True:
        password = getpass.getpass("Create password (8+ characters): ")
        if len(password) < 8:
            print("Password must be at least 8 characters.")
            continue
        confirm = getpass.getpass("Confirm password: ")
        if password != confirm:
            print("Passwords do not match. Try again.")
            continue
        break
    salt = secrets.token_bytes(16)
    account = {"username": username, "salt": salt.hex(), "password_hash": password_hash(password, salt)}
    AUTH_FILE.write_text(json.dumps(account))
    try:
        AUTH_FILE.chmod(0o600)
    except OSError:
        pass
    USERNAME = username
    print("Account created. Password stored as a salted hash.")
    return account

def verify_password(account, prompt_text="NEXORA password: "):
    entered = getpass.getpass(prompt_text)
    try:
        salt = bytes.fromhex(account["salt"])
        return secrets.compare_digest(password_hash(entered, salt), account["password_hash"])
    except (KeyError, ValueError, TypeError):
        return False

def require_download_password(account):
    if not verify_password(account, "NEXORA password required: "):
        print("Access denied. Operation cancelled.")
        return False
    return True

def run_pkg(args):
    if not shutil.which("pkg"):
        raise ValueError("Package manager commands are available in Termux only.")
    result = subprocess.run(["pkg", *args], check=False)
    if result.returncode:
        print(f"Package manager exited with code {result.returncode}.")


LANGUAGES = [
    ("Java", "java", "openjdk-21", ".java"),
    ("Python", "python", "python", ".py"),
    ("C", "c", "clang", ".c"),
    ("C++", "cpp", "clang", ".cpp"),
    ("JavaScript", "javascript", "nodejs", ".js"),
    ("HTML", "html", None, ".html"),
    ("Rust", "rust", "rust", ".rs"),
    ("Go", "go", "golang", ".go"),
    ("PHP", "php", "php", ".php"),
    ("Ruby", "ruby", "ruby", ".rb"),
]
LANGUAGE_ALIASES = {
    "java": "java", "python": "python", "py": "python",
    "c": "c", "cpp": "cpp", "c++": "cpp",
    "javascript": "javascript", "js": "javascript",
    "html": "html", "rust": "rust", "rs": "rust",
    "go": "go", "php": "php", "ruby": "ruby",
}
TEMPLATES = {
    "python": 'def main():\n    print("Hello from NEXORA")\n\nif __name__ == "__main__":\n    main()\n',
    "java": 'public class {class_name} {{\n    public static void main(String[] args) {{\n        System.out.println("Hello from NEXORA");\n    }}\n}}\n',
    "c": '#include <stdio.h>\n\nint main(void) {\n    printf("Hello from NEXORA\\\n");\n    return 0;\n}\n',
    "cpp": '#include <iostream>\n\nint main() {\n    std::cout << "Hello from NEXORA\\\n";\n    return 0;\n}\n',
    "javascript": 'console.log("Hello from NEXORA");\n',
    "html": '<!doctype html>\n<html lang="en">\n<head>\n  <meta charset="utf-8">\n  <meta name="viewport" content="width=device-width, initial-scale=1">\n  <title>NEXORA page</title>\n</head>\n<body>\n  <h1>Hello from NEXORA</h1>\n</body>\n</html>\n',
    "rust": 'fn main() {\n    println!("Hello from NEXORA");\n}\n',
    "go": 'package main\n\nimport "fmt"\n\nfunc main() {\n    fmt.Println("Hello from NEXORA")\n}\n',
    "php": '<?php\necho "Hello from NEXORA\\\n";\n',
    "ruby": 'puts "Hello from NEXORA"\n',
}

def language_menu():
    print(paint("NEXORA LANGUAGE TOOLCHAINS", "1;94"))
    print("-" * 58)
    for i, (name, key, package, ext) in enumerate(LANGUAGES, 1):
        detail = "markup — no compiler needed" if package is None else f"installs {package}"
        print(f"{i:>2}. {name:<12} {ext:<7} {detail}")
    print("-" * 58)
    print("Choose numbers separated by commas, or type all.")
    print("HTML is ready to create immediately; it does not need a compiler.")

def install_languages(account):
    if not shutil.which("pkg"):
        raise ValueError("Language installation is available in Termux only.")
    language_menu()
    choice = input("Install which languages? ").strip().lower()
    if choice in ("q", "quit", "cancel", ""):
        print("No languages selected.")
        return
    selected = []
    if choice == "all":
        selected = LANGUAGES[:]
    else:
        for token in choice.split(","):
            token = token.strip()
            if not token.isdigit() or not 1 <= int(token) <= len(LANGUAGES):
                raise ValueError(f"Invalid selection: {token}")
            item = LANGUAGES[int(token)-1]
            if item not in selected:
                selected.append(item)
    packages = sorted({item[2] for item in selected if item[2]})
    if not packages:
        print("HTML needs no package. Create a page with: new html index")
        return
    if not require_download_password(account):
        return
    print("Installing:", ", ".join(packages))
    run_pkg(["install", *packages])

def create_source_file(language, filename):
    key = LANGUAGE_ALIASES.get(language.lower())
    if not key:
        raise ValueError("Unknown language. Use: new LANGUAGE filename")
    ext = next(item[3] for item in LANGUAGES if item[1] == key)
    name = Path(filename).name
    if not name or name in (".", ".."):
        raise ValueError("Provide a valid filename.")
    if not name.lower().endswith(ext):
        name += ext
    target = safe_path(name)
    if target.exists():
        raise ValueError(f"File already exists: {target}")
    template = TEMPLATES[key]
    if key == "java":
        class_name = re.sub(r"[^A-Za-z0-9_]", "", Path(name).stem) or "Main"
        if class_name[0].isdigit():
            class_name = "Main" + class_name
        template = template.format(class_name=class_name)
    target.write_text(template)
    print(f"Created {target}")
    print(f"Edit with: nano {target.name}")

def run_source_file(filename):
    path = safe_path(filename)
    if not path.is_file():
        raise ValueError(f"run: file not found: {path}")
    ext = path.suffix.lower()
    commands = {
        ".py": ["python", str(path)],
        ".js": ["node", str(path)],
        ".php": ["php", str(path)],
        ".rb": ["ruby", str(path)],
        ".go": ["go", "run", str(path)],
        ".rs": ["rustc", str(path), "-o", str(path.with_suffix(""))],
        ".c": ["clang", str(path), "-o", str(path.with_suffix(""))],
        ".cpp": ["clang++", str(path), "-o", str(path.with_suffix(""))],
        ".java": ["javac", str(path)],
    }
    if ext == ".html":
        print(f"HTML page created: {path}")
        print("Open it in a browser to view it.")
        return
    command = commands.get(ext)
    if not command:
        raise ValueError(f"run: unsupported file extension: {ext or '(none)'}")
    executable = command[0]
    if not shutil.which(executable):
        raise ValueError(f"{executable} is not installed. Use 'go get languages' first.")
    if ext in (".c", ".cpp", ".rs"):
        result = subprocess.run(command, cwd=str(path.parent), check=False)
        if result.returncode:
            return
        binary = path.with_suffix("")
        subprocess.run([str(binary)], cwd=str(path.parent), check=False)
    elif ext == ".java":
        result = subprocess.run(command, cwd=str(path.parent), check=False)
        if result.returncode == 0:
            subprocess.run(["java", "-cp", str(path.parent), path.stem], cwd=str(path.parent), check=False)
    else:
        subprocess.run(command, cwd=str(path.parent), check=False)


def cmd_run(argv):
    global cwd, GREEN, ROOT_MODE, DEV_MODE
    if not argv: return
    cmd, *a = argv
    try:
        if cmd in ("exit","quit"):
            if ROOT_MODE:
                ROOT_MODE = False
                print("Returned to regular user.")
                return
            raise SystemExit
        elif cmd == "su":
            if ROOT_MODE: print("Already in NEXORA root mode.")
            elif verify_password(ACCOUNT, "Password to enter NEXORA root: "):
                ROOT_MODE = True
                print("Entered NEXORA root mode. This is not Android root access.")
            else: print("Authentication failed.")
        elif cmd == "passwd":
            if not ROOT_MODE: raise ValueError("passwd: root access required (use su).")
            target = a[0] if a else USERNAME
            if target != USERNAME: raise ValueError("Only the current NEXORA account exists in this version.")
            while True:
                new_password = getpass.getpass("New password (8+ characters): ")
                if len(new_password) < 8:
                    print("Password must be at least 8 characters.")
                    continue
                confirm = getpass.getpass("Confirm new password: ")
                if new_password != confirm:
                    print("Passwords do not match. Try again.")
                    continue
                break
            salt = secrets.token_bytes(16)
            ACCOUNT["salt"] = salt.hex()
            ACCOUNT["password_hash"] = password_hash(new_password, salt)
            AUTH_FILE.write_text(json.dumps(ACCOUNT))
            try: AUTH_FILE.chmod(0o600)
            except OSError: pass
            print(f"Password updated for {target}.")
        elif cmd == "dev":
            action = a[0].lower() if a else "on"
            if action in ("on", "mode", "start"):
                if DEV_MODE:
                    print("NEXORA Dev Mode is already active.")
                    return
                print(paint("NEXORA DEVELOPER AUTHENTICATION", "1;94"))
                print("Authenticate with the local NEXORA account created on this device.")
                print("Website account login will be available after NEXORA HOST authentication is connected.")
                for attempt in range(3):
                    entered_username = input("Username: ").strip()
                    if entered_username != USERNAME:
                        print("Authentication failed: unknown username.")
                        continue
                    if verify_password(ACCOUNT, "Password: "):
                        DEV_MODE = True
                        print(paint("[PASS] Account verified", "1;92"))
                        print(paint("[PASS] Developer session active", "1;92"))
                        print("NEXORA DEV MODE ACTIVE")
                        print("Use 'dev status' to check or 'dev exit' to leave.")
                        break
                    print("Authentication failed: incorrect password.")
                else:
                    print("Too many failed attempts. Dev Mode was not enabled.")
            elif action in ("exit", "off", "stop"):
                if DEV_MODE:
                    DEV_MODE = False
                    print("NEXORA Dev Mode disabled.")
                else:
                    print("NEXORA Dev Mode is not active.")
            elif action == "status":
                print("NEXORA Dev Mode:", "ACTIVE" if DEV_MODE else "INACTIVE")
                print("Account:", USERNAME)
            else:
                raise ValueError("Usage: dev [on|status|exit]")
        elif cmd == "help": help_text()
        elif cmd == "history": show_history()
        elif cmd == "new":
            if len(a) != 2: raise ValueError("Usage: new LANGUAGE FILENAME")
            create_source_file(a[0], a[1])
        elif cmd == "run":
            if len(a) != 1: raise ValueError("Usage: run FILENAME")
            run_source_file(a[0])
        elif cmd == "edit":
            if len(a) != 1: raise ValueError("Usage: edit FILENAME")
            edit_file(safe_path(a[0]))
        elif cmd == "wifi":
            run_wifi(a)
        elif cmd == "net":
            run_net(a)
        elif cmd == "router":
            run_router(a)
        elif cmd == "version": print(f"NEXORA OS v{VERSION} (Termux edition)")
        elif cmd == "neofetch": neofetch()
        elif cmd == "nexora":
            banner()
            print("A Linux-inspired user-space environment")
        elif cmd == "clear":
            os.system("clear")
        elif cmd == "color":
            if not a or a[0] not in ("b", "default"):
                print("Usage: color b | color default")
            else:
                GREEN = (a[0] == "b")
                os.system("clear")
                if sys.stdout.isatty():
                    sys.stdout.write("\033[32m" if GREEN else "\033[0m")
                    sys.stdout.flush()
                print("NEXORA terminal restarted in " + ("green" if GREEN else "default") + " mode.")
        elif cmd == "pwd": print(cwd)
        elif cmd == "home": cwd = HOME
        elif cmd == "phone":
            if not PHONE_STORAGE.is_dir():
                raise ValueError("Phone storage is not enabled. Exit NEXORA, run termux-setup-storage in Termux, allow the permission, then restart NEXORA.")
            if not os.access(PHONE_STORAGE, os.R_OK):
                raise ValueError("NEXORA cannot read shared storage. Check Termux storage permission in Android settings.")
            cwd = PHONE_STORAGE.resolve()
            print("Opened Android shared storage:", cwd)
        elif cmd == "whoami": print("root" if ROOT_MODE else USERNAME)
        elif cmd == "hostname": print(socket.gethostname())
        elif cmd == "date": print(datetime.now().astimezone().strftime("%a %b %d %H:%M:%S %Z %Y"))
        elif cmd == "uptime": print(f"NEXORA session uptime: {int(time.monotonic()-started)} seconds")
        elif cmd == "uname":
            if a and a[0] == "-a": print(platform.uname())
            else: print(platform.system())
        elif cmd == "sysinfo":
            print(f"System: {platform.system()} {platform.release()}"); print(f"Machine: {platform.machine()}")
            print(f"Python: {platform.python_version()}"); print(f"Workspace: {HOME}")
        elif cmd == "ls":
            p = safe_path(a[0]) if a else cwd
            for x in sorted(p.iterdir(), key=lambda z:(not z.is_dir(),z.name.lower())):
                print(x.name + ("/" if x.is_dir() else ""))
        elif cmd == "cd":
            p = safe_path(a[0]) if a else HOME
            if not p.is_dir(): raise ValueError(f"cd: not a directory: {p}")
            cwd = p
        elif cmd == "mkdir":
            if not a: raise ValueError("mkdir: missing operand")
            for x in a: safe_path(x).mkdir(parents=True, exist_ok=False)
        elif cmd == "touch":
            if not a: raise ValueError("touch: missing operand")
            for x in a: safe_path(x).touch(exist_ok=True)
        elif cmd == "cat":
            if not a: raise ValueError("cat: missing file operand")
            for x in a: print(safe_path(x).read_text(errors="replace"), end="")
        elif cmd in ("cp","mv"):
            if len(a)!=2: raise ValueError(f"{cmd}: usage: {cmd} SOURCE DEST")
            src,dst=map(safe_path,a)
            if cmd=="cp":
                shutil.copytree(src,dst) if src.is_dir() else shutil.copy2(src,dst)
            else: shutil.move(str(src),str(dst))
        elif cmd == "rm":
            if not a: raise ValueError("rm: missing operand")
            for x in a:
                p=safe_path(x)
                if p.is_dir(): raise ValueError("rm: refusing directory; use rmdir for an empty directory")
                if in_phone_storage(p):
                    confirm = input(f"Delete phone file {p}? Type DELETE to confirm: ")
                    if confirm != "DELETE":
                        print("Skipped:", p)
                        continue
                p.unlink()
        elif cmd == "rmdir":
            if not a: raise ValueError("rmdir: missing operand")
            for x in a: safe_path(x).rmdir()
        elif cmd == "tree":
            root=safe_path(a[0]) if a else cwd
            for base, dirs, files in os.walk(root):
                rel=Path(base).relative_to(root)
                depth=len(rel.parts)
                dirs[:] = sorted(d for d in dirs if d != "__pycache__")
                for name in sorted(dirs)+sorted(files):
                    print("  "*depth+"|-- "+name+("/" if (Path(base)/name).is_dir() else ""))
        elif cmd == "find":
            if len(a)<2: raise ValueError("find: usage: find PATH NAME")
            root=safe_path(a[0]); needle=a[1].lower()
            for p in root.rglob("*"):
                if needle in p.name.lower(): print(p)
        elif cmd == "stat":
            if not a: raise ValueError("stat: missing operand")
            p=safe_path(a[0]); s=p.stat()
            print(f"File: {p}\nType: {'directory' if p.is_dir() else 'file'}\nSize: {s.st_size} bytes\nModified: {datetime.fromtimestamp(s.st_mtime)}")
        elif cmd == "echo": print(" ".join(a))
        elif cmd in ("head","tail","wc","sort","grep"):
            if cmd=="grep":
                if len(a)<2: raise ValueError("grep: usage: grep PATTERN FILE")
                lines=safe_path(a[1]).read_text(errors="replace").splitlines()
                for n,line in enumerate(lines,1):
                    if a[0] in line: print(f"{n}:{line}")
            else:
                if not a: raise ValueError(f"{cmd}: missing file operand")
                lines=safe_path(a[0]).read_text(errors="replace").splitlines()
                if cmd=="head": print("\n".join(lines[:10]))
                elif cmd=="tail": print("\n".join(lines[-10:]))
                elif cmd=="sort": print("\n".join(sorted(lines)))
                else: print(f"{len(lines)} lines, {sum(len(x.split()) for x in lines)} words, {sum(len(x) for x in lines)} characters")
        elif cmd == "df":
            u=shutil.disk_usage(HOME); print(f"Workspace disk: total {fmt_size(u.total)}  used {fmt_size(u.used)}  free {fmt_size(u.free)}")
        elif cmd == "du":
            p=safe_path(a[0]) if a else cwd
            total=sum(x.stat().st_size for x in p.rglob("*") if x.is_file()) if p.is_dir() else p.stat().st_size
            print(f"{fmt_size(total)}\t{p}")
        elif cmd == "free":
            try:
                data=Path("/proc/meminfo").read_text().splitlines()
                for line in data[:3]: print(line)
            except OSError: print("Memory details are not available on this device.")
        elif cmd == "env":
            for k,v in sorted(os.environ.items()): print(f"{k}={v}")
        elif cmd == "ps":
            print("PID  COMMAND")
            try:
                for p in Path("/proc").iterdir():
                    if p.name.isdigit():
                        try: print(f"{p.name}  { (p/'comm').read_text().strip() }")
                        except OSError: pass
            except OSError: print(f"{os.getpid()}  nexora")
        elif cmd == "go":
            if not a: raise ValueError("Usage: go get|list|search|info|update|remove")
            action = a[0].lower()
            if action == "get" and len(a) == 2 and a[1].lower() == "languages":
                install_languages(ACCOUNT)
            elif action == "list" and len(a) == 1: run_pkg(["list-installed"])
            elif action == "search" and len(a) == 2: run_pkg(["search", a[1]])
            elif action == "info" and len(a) == 2: run_pkg(["show", a[1]])
            elif action == "get" and len(a) == 2:
                package = a[1].lower()
                if not re.fullmatch(r"[a-z0-9][a-z0-9+._-]*", package): raise ValueError("go get: invalid package name")
                if not require_download_password(ACCOUNT): return
                run_pkg(["install", package])
            elif action == "update" and len(a) == 1:
                if not ROOT_MODE: raise ValueError("go update: root mode required (use su).")
                run_pkg(["update"])
                run_pkg(["upgrade"])
            elif action == "remove" and len(a) == 2:
                if not ROOT_MODE: raise ValueError("go remove: root mode required (use su).")
                package = a[1].lower()
                if not re.fullmatch(r"[a-z0-9][a-z0-9+._-]*", package): raise ValueError("go remove: invalid package name")
                run_pkg(["uninstall", package])
            else: raise ValueError("Usage: go get languages|PACKAGE | list | search NAME | info PACKAGE | update | remove PACKAGE")
        elif cmd == "ip":
            print("Hostname:",socket.gethostname())
            try: print("Addresses:",", ".join(sorted({x[4][0] for x in socket.getaddrinfo(socket.gethostname(),None)})))
            except OSError as e: print("Address lookup:",e)
            print("Note: interface details depend on Android/Termux permissions.")
        elif cmd == "nslookup":
            if not a: raise ValueError("nslookup: usage: nslookup HOST")
            for item in sorted({x[4][0] for x in socket.getaddrinfo(a[0],None)}): print(item)
        elif cmd == "ping":
            if not a: raise ValueError("ping: usage: ping HOST")
            try:
                ip=socket.gethostbyname(a[0]); start=time.monotonic()
                with socket.create_connection((ip,443),timeout=4): pass
                print(f"HTTPS TCP check: {a[0]} ({ip}) reachable in {(time.monotonic()-start)*1000:.1f} ms")
                print("Note: this is a TCP port 443 check, not ICMP ping.")
            except OSError as e: print(f"Host check failed: {e}")
        elif cmd in ("curl","wget"):
            if not a: raise ValueError(f"{cmd}: usage: {cmd} URL")
            if cmd == "wget" and not require_download_password(ACCOUNT):
                return
            url=a[0]
            if not url.startswith(("https://","http://")): raise ValueError("Please provide an http:// or https:// URL")
            req=urllib.request.Request(url,headers={"User-Agent":"NEXORA-Termux/0.2"})
            with urllib.request.urlopen(req,timeout=15) as r:
                data=r.read(2_000_000)
                name=Path(urllib.parse.urlparse(r.url).path).name or "index.html"
                if cmd=="wget":
                    dest=safe_path(name); dest.write_bytes(data); print(f"Saved {dest} ({len(data)} bytes)")
                else:
                    print(f"HTTP {r.status} {r.reason}"); print(data.decode("utf-8",errors="replace")[:5000])
        elif cmd in ("nano", "vim", "vi", "micro"):
            executable = shutil.which(cmd)
            if not executable:
                raise ValueError(f"{cmd}: editor is not installed. Install it with: go get {cmd}")
            editor_args = []
            for item in a:
                if item.startswith("-"):
                    editor_args.append(item)
                else:
                    editor_args.append(str(safe_path(item)))
            subprocess.run([executable, *editor_args], cwd=str(cwd), check=False)
        else:
            suggestion = command_suggestion(cmd)
            print(f"{cmd}: command not found. Type help.")
            if suggestion:
                print(f"Did you mean: {suggestion}?")
    except PermissionError as e:
        blocked = str(e.filename or "")
        if "/Android/data" in blocked or "/Android/obb" in blocked:
            print(
                f"{cmd}: Android protects this folder from normal Termux access. "
                "NEXORA cannot bypass Android's storage restrictions. "
                "Try Downloads, Documents, Pictures or DCIM instead.",
                file=sys.stderr,
            )
        else:
            print(f"{cmd}: permission denied: {blocked or e}", file=sys.stderr)
    except (OSError, ValueError, shutil.Error, urllib.error.URLError) as e:
        print(f"{cmd}: {e}", file=sys.stderr)

def main():
    global ACCOUNT
    ACCOUNT = setup_or_load_account()
    smart_ready = configure_smart_terminal(HOME / ".nexora_history", lambda: cwd, [
        "help", "exit", "quit", "history", "ls", "phone", "home", "pwd", "cd",
        "mkdir", "touch", "cat", "cp", "mv", "rm", "rmdir", "tree", "find", "stat",
        "echo", "grep", "head", "tail", "wc", "sort", "whoami", "hostname", "uname",
        "sysinfo", "date", "uptime", "df", "du", "free", "ps", "env", "go", "new",
        "run", "edit", "dev", "wifi", "net", "router", "ip", "ping", "nslookup",
        "curl", "wget", "su", "passwd", "neofetch", "nexora", "version", "color", "clear",
    ])
    if not smart_ready:
        print("Smart completion unavailable on this Python build; command suggestions still work.")
    banner()
    print("Termux edition")
    print(f"Workspace: {HOME}")
    print("Type 'help' for commands, 'exit' to quit.\n")
    while True:
        try: line=input(prompt())
        except (EOFError, KeyboardInterrupt):
            print("\nUse 'exit' to close NEXORA."); continue
        try: cmd_run(shlex.split(line))
        except SystemExit:
            save_history()
            print("NEXORA session closed.")
            break
        except ValueError as e: print("NEXORA:",e)

if __name__=="__main__": main()
