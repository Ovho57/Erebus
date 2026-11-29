"""NEXORA VANGUARD — Android / Termux tool catalogue.

This edition lists Android-friendly command-line tools only. It does not
pretend desktop-only tools are available in Termux.
"""
from __future__ import annotations

import os
import shutil
from dataclasses import dataclass


@dataclass(frozen=True)
class Tool:
    name: str
    command: str
    department: str
    description: str
    purpose: str
    package: str
    executable: str
    usage: str
    safety: str


TOOLS = [
    Tool(
        "Nmap", "nmap", "NETWORK INVENTORY",
        "Network discovery and service identification utility.",
        "Inventory devices and services on your own network or an approved lab.",
        "nmap", "nmap", "nmap --version  |  nmap --help",
        "Only inspect networks and devices you own or have permission to assess.",
    ),
    Tool(
        "SQLmap", "sqlmap", "WEB APPLICATION LEARNING",
        "Open-source utility for studying SQL injection risks in controlled labs.",
        "Learn how unsafe database input handling can be detected in intentionally vulnerable training apps.",
        "sqlmap", "sqlmap", "sqlmap --version  |  sqlmap --help",
        "Use only a local training app that you control. Do not test public websites.",
    ),
    Tool(
        "Netcat", "nc", "NETWORK UTILITIES",
        "Small command-line utility for basic network connections and diagnostics.",
        "Learn about client/server connections in a local test environment.",
        "netcat-openbsd", "nc", "nc -h",
        "Connect only to devices and services you own or are authorised to use.",
    ),
    Tool(
        "cURL", "curl", "WEB & API DIAGNOSTICS",
        "Command-line tool for making HTTP requests and retrieving web resources.",
        "Inspect responses from your own website or a public API intended for testing.",
        "curl", "curl", "curl --version  |  curl --help",
        "Do not send unwanted traffic or submit private information to untrusted services.",
    ),
    Tool(
        "OpenSSL", "openssl", "CRYPTOGRAPHY & TLS",
        "Toolkit for inspecting certificates and learning about TLS and cryptographic formats.",
        "Review certificate information and test cryptographic concepts locally.",
        "openssl", "openssl", "openssl version  |  openssl help",
        "Protect private keys and never share passwords or secret key material.",
    ),
    Tool(
        "WHOIS", "whois", "DOMAIN INFORMATION",
        "Looks up publicly available domain registration information.",
        "Review public registration details for domains relevant to your own projects.",
        "whois", "whois", "whois --help",
        "Public registration data may be incomplete or privacy-protected.",
    ),
    Tool(
        "DNS Utils", "dig", "DNS DIAGNOSTICS",
        "DNS lookup utility for checking domain name records.",
        "Troubleshoot DNS configuration for your own domains and lab services.",
        "dnsutils", "dig", "dig -h",
        "Use queries responsibly and follow the DNS provider's acceptable-use rules.",
    ),
    Tool(
        "Traceroute", "traceroute", "NETWORK DIAGNOSTICS",
        "Shows the network path taken toward a destination where supported.",
        "Troubleshoot routing and connectivity to systems you are permitted to test.",
        "inetutils", "traceroute", "traceroute --help",
        "Use for basic diagnostics; network paths can expose infrastructure information.",
    ),
    Tool(
        "IP Route", "ip", "DEVICE NETWORKING",
        "Displays local network interfaces, addresses and routing information.",
        "Understand your Android device's local network configuration.",
        "iproute2", "ip", "ip -help",
        "Prefer read-only commands; changing routes can interrupt connectivity.",
    ),
]


def _is_termux() -> bool:
    return "ANDROID_ROOT" in os.environ or "com.termux" in os.environ.get("PREFIX", "")


def _heading(subtitle: str) -> None:
    print("\033[1;96m")
    print("  NEXORA VANGUARD")
    print("  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"  {subtitle}")
    print("\033[0m")


def _status(tool: Tool) -> str:
    return "INSTALLED" if shutil.which(tool.executable) else "NOT INSTALLED"


def _table() -> None:
    _heading("ANDROID / TERMUX TOOLKIT")
    print(f"  Edition: TERMUX  |  Tools: {len(TOOLS)}")
    print()
    print(f"  {'COMMAND':<23} {'TOOL':<18} {'STATUS':<15} DESCRIPTION")
    print("  " + "-" * 100)
    for tool in TOOLS:
        command = "vanguard " + tool.command
        print(f"  {command:<23} {tool.name:<18} {_status(tool):<15} {tool.description}")
    print()
    print("  Details : vanguard TOOL help")
    print("  Example : vanguard nmap help")
    print("  Install : go get PACKAGE")
    print("  Note    : Only Android / Termux-compatible entries are shown.")


def _detail(tool: Tool) -> None:
    _heading(tool.name.upper())
    print(f"  Command       : vanguard {tool.command}")
    print(f"  Department    : {tool.department}")
    print(f"  Availability  : {_status(tool)}")
    print()
    print("  DESCRIPTION")
    print(f"  {tool.description}")
    print()
    print("  WHAT IT DOES")
    print(f"  {tool.purpose}")
    print()
    print("  TERMUX PACKAGE")
    print(f"  Package name  : {tool.package}")
    print(f"  Install       : go get {tool.package}")
    print()
    print("  BASIC HELP")
    print(f"  {tool.usage}")
    print()
    print("  SAFETY")
    print(f"  {tool.safety}")
    print()
    print("  VANGUARD currently provides catalogue and help information.")
    print("  Installation is handled by NEXORA's package manager; tool launch")
    print("  shortcuts will be added after each tool is tested on Termux.")


def run(args: list[str]) -> None:
    if not _is_termux():
        print("NEXORA VANGUARD Android edition is designed for Termux.")
        print("Run it inside Termux on Android.")
        return

    if not args or args[0].lower() in ("help", "--help", "-h", "tools", "list"):
        _table()
        return

    command = args[0].lower()
    tool = next((item for item in TOOLS if item.command == command), None)
    if tool is None:
        print(f"Unknown Termux tool: {command}")
        print("Run: vanguard help")
        return

    if len(args) == 2 and args[1].lower() in ("help", "--help", "-h"):
        _detail(tool)
        return

    print(f"{tool.name} is listed in the Termux catalogue.")
    print(f"Check availability with: vanguard {tool.command} help")
    print("Use 'go get " + tool.package + "' to install it through NEXORA.")
