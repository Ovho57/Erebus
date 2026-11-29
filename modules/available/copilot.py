"""JARVIS launcher for the official GitHub Copilot CLI.

GitHub documents npm installation with Node.js 22+. Android/Termux is not
listed as a supported platform, so installation there is best-effort.
"""
import shutil
import subprocess

PACKAGE = "@github/copilot"

def _run(args):
    return subprocess.run(args, check=False)

def install():
    node = shutil.which("node")
    npm = shutil.which("npm")
    if not node or not npm:
        raise RuntimeError(
            "GitHub Copilot CLI needs Node.js 22+ and npm. "
            "Install a compatible Node.js release in Termux, then retry."
        )
    version = subprocess.run([node, "--version"], capture_output=True, text=True, check=False)
    if version.returncode != 0:
        raise RuntimeError("Could not check Node.js version.")
    try:
        major = int(version.stdout.strip().lstrip("v").split(".")[0])
    except (ValueError, IndexError):
        raise RuntimeError("Could not understand the Node.js version.")
    if major < 22:
        raise RuntimeError("GitHub Copilot CLI requires Node.js 22 or later.")
    print("Installing the official GitHub Copilot CLI from npm...")
    result = _run([npm, "install", "--global", PACKAGE])
    if result.returncode != 0:
        raise RuntimeError(
            "npm could not install GitHub Copilot CLI. "
            "Termux/Android is not listed among GitHub's officially supported platforms."
        )
    if not shutil.which("copilot"):
        raise RuntimeError("Install finished, but the 'copilot' executable was not found.")
    print("Official GitHub Copilot CLI installed.")
    print("First launch: type /login and follow GitHub's sign-in steps.")

def uninstall():
    npm = shutil.which("npm")
    if not npm:
        raise RuntimeError("npm is required to uninstall @github/copilot.")
    result = _run([npm, "uninstall", "--global", PACKAGE])
    if result.returncode != 0:
        raise RuntimeError("npm could not uninstall @github/copilot.")

def run():
    executable = shutil.which("copilot")
    if not executable:
        raise RuntimeError(
            "GitHub Copilot CLI is not installed. Run 'go get copilot' first."
        )
    print("Starting official GitHub Copilot CLI (JARVIS launcher)...")
    result = subprocess.run([executable])
    if result.returncode:
        print(f"Copilot CLI exited with code {result.returncode}.")

