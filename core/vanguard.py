"""NEXORA VANGUARD — Android / Termux tool catalogue.

This edition lists Android-friendly command-line tools only. It does not
pretend desktop-only tools are available in Termux.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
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


# Desktop-only entries are kept separate from the Android catalogue.
PC_ONLY_TOOLS = [
    Tool("Wireshark", "wireshark", "NETWORK ANALYSIS",
         "Graphical network protocol analyser.",
         "Inspect authorised packet captures and troubleshoot protocols.",
         "wireshark", "wireshark", "Open a saved PCAP in Wireshark.",
         "Capture only traffic you are permitted to inspect."),
    Tool("TShark", "tshark", "NETWORK ANALYSIS",
         "Command-line network protocol analyser.",
         "Read packet captures you are authorised to inspect.",
         "wireshark", "tshark", "tshark --version | tshark --help",
         "Analyse only captures you own or are authorised to inspect."),
    Tool("Burp Suite", "burp", "WEB SECURITY",
         "Web application testing proxy.",
         "Learn HTTP request and response analysis in a local training lab.",
         "", "burpsuite", "Open Burp Suite and use its built-in training materials.",
         "Keep testing inside your own lab or explicitly authorised scope."),
    Tool("OWASP ZAP", "zaproxy", "WEB SECURITY",
         "Open-source web application security testing proxy.",
         "Learn web security using intentionally vulnerable local applications.",
         "zaproxy", "zaproxy", "Open ZAP and follow its Quick Start guide.",
         "Use only approved lab targets."),
    Tool("Gobuster", "gobuster", "WEB SECURITY",
         "Content discovery utility for authorised web application reviews.",
         "Review routes on an application you control.",
         "gobuster", "gobuster", "gobuster --help",
         "Stay within written testing scope."),
    Tool("FFUF", "ffuf", "WEB SECURITY",
         "Web fuzzing utility for controlled application testing.",
         "Study routing and input handling in a local training lab.",
         "ffuf", "ffuf", "ffuf -h",
         "Use only local or explicitly authorised applications."),
    Tool("Nikto", "nikto", "WEB SECURITY",
         "Web server configuration review utility.",
         "Learn common server configuration issues in a test environment.",
         "nikto", "nikto", "nikto -Help",
         "Use only approved lab systems."),
    Tool("Nuclei", "nuclei", "VULNERABILITY RESEARCH",
         "Template-based checker for known issues and configuration weaknesses.",
         "Study vulnerability checks against intentionally vulnerable lab assets.",
         "nuclei", "nuclei", "nuclei -h",
         "Restrict checks to approved lab assets."),
    Tool("SearchSploit", "searchsploit", "SECURITY RESEARCH",
         "Offline search interface for public vulnerability references.",
         "Research advisories and affected software versions.",
         "exploitdb", "searchsploit", "searchsploit --help",
         "Treat exploit references as research material."),
    Tool("YARA", "yara", "MALWARE ANALYSIS",
         "Pattern-matching tool for classifying files with YARA rules.",
         "Identify known patterns during defensive file analysis.",
         "yara", "yara", "yara --help",
         "Use trusted rules; a match is not proof of malware."),
    Tool("Trivy", "trivy", "DEPENDENCY SECURITY",
         "Scanner for vulnerabilities and misconfigurations in software artifacts.",
         "Review your own project dependencies and container configurations.",
         "trivy", "trivy", "trivy --help",
         "Scan assets you own or are authorised to assess."),
    Tool("Ghidra", "ghidra", "REVERSE ENGINEERING",
         "Desktop software reverse-engineering suite.",
         "Study program structure and perform defensive code review.",
         "", "ghidra", "Launch Ghidra and consult its bundled documentation.",
         "Analyse software you own or are authorised to examine."),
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


def _catalogue() -> tuple[str, list[Tool]]:
    if _is_termux():
        return "TERMUX", TOOLS
    return "PC", TOOLS + PC_ONLY_TOOLS


def _table(edition: str, items: list[Tool]) -> None:
    title = "ANDROID / TERMUX TOOLKIT" if edition == "TERMUX" else "DESKTOP PC TOOLKIT"
    _heading(title)
    print(f"  Edition: {edition}  |  Tools: {len(items)}")
    print()
    print(f"  {'COMMAND':<25} {'TOOL':<22} {'STATUS':<15} DESCRIPTION")
    print("  " + "-" * 105)
    for tool in items:
        print(f"  {'vanguard ' + tool.command:<25} {tool.name:<22} {_status(tool):<15} {tool.description}")
    print()
    print("  Details : vanguard TOOL help")
    print("  Example : vanguard nmap help")
    if edition == "TERMUX":
        print("  Install : go get PACKAGE")
    else:
        print("  Install : see the PC package / installer notes in tool help")
    print("  Only tools intended for this platform are displayed.")


def _detail(tool: Tool, edition: str) -> None:
    _heading(tool.name.upper())
    print(f"  Command       : vanguard {tool.command}")
    print(f"  Department    : {tool.department}")
    print(f"  Edition       : {edition}")
    print(f"  Availability  : {_status(tool)}")
    print()
    print("  DESCRIPTION")
    print(f"  {tool.description}")
    print()
    print("  WHAT IT DOES")
    print(f"  {tool.purpose}")
    print()
    print("  INSTALLATION")
    if edition == "TERMUX":
        package = tool.package or "No Termux package listed"
        print(f"  Termux package: {package}")
        if tool.package:
            print(f"  NEXORA command: go get {tool.package}")
    else:
        print("  PC installer  : Use the official project installer or your PC package manager.")
        print("  Platform note : Desktop availability depends on your operating system and dependencies.")
    print()
    print("  BASIC HELP")
    print(f"  {tool.usage}")
    print()
    print("  SAFETY")
    print(f"  {tool.safety}")
    print()
    print("  VANGUARD currently provides catalogue and help information.")
    print("  Tool launch shortcuts will be added after platform testing.")


def run(args: list[str]) -> None:
    edition, items = _catalogue()
    if not args or args[0].lower() in ("help", "--help", "-h", "tools", "list"):
        _table(edition, items)
        return

    command = args[0].lower()
    tool = next((item for item in items if item.command == command), None)
    if tool is None:
        print(f"Tool '{command}' is not listed in the {edition} edition.")
        print("Run: vanguard help")
        return

    if len(args) == 2 and args[1].lower() in ("help", "--help", "-h"):
        _detail(tool, edition)
        return

    # Read-only HTTP response-header check for the Termux edition.
    if edition == "TERMUX" and tool.command == "curl":
        if len(args) != 2:
            print("Usage: vanguard curl URL")
            print("Example: vanguard curl https://example.com")
            print("This launcher performs a read-only HEAD request and displays response headers.")
            return

        url = args[1]
        from urllib.parse import urlsplit
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password:
            print("Invalid URL. Use a complete http:// or https:// URL without embedded credentials.")
            return

        executable = shutil.which("curl")
        if not executable:
            print("The curl utility is not installed.")
            print("Install it in Termux with: go get curl")
            return

        print(f"VANGUARD HTTP HEADER CHECK  |  {parsed.hostname}")
        print("-" * 58)
        try:
            result = subprocess.run(
                [executable, "--head", "--location", "--max-redirs", "5",
                 "--connect-timeout", "10", "--max-time", "20",
                 "--silent", "--show-error", "--", url],
                check=False,
                timeout=22,
                text=True,
                capture_output=True,
            )
            if result.stdout:
                print(result.stdout.rstrip())
            if result.stderr:
                print(result.stderr.rstrip())
            if result.returncode:
                print(f"HTTP header check finished with curl exit code {result.returncode}.")
        except subprocess.TimeoutExpired:
            print("HTTP header check timed out.")
        except OSError as exc:
            print(f"Could not start curl: {exc}")
        return

    # Safe, read-only DNS lookup launcher for the Termux edition.
    if edition == "TERMUX" and tool.command == "dig":
        if len(args) not in (2, 3):
            print("Usage: vanguard dig DOMAIN [A|AAAA|MX|NS|TXT|CNAME|SOA]")
            print("Example: vanguard dig example.com MX")
            return

        domain = args[1].rstrip(".")
        record = args[2].upper() if len(args) == 3 else "A"
        valid_domain = (
            len(domain) <= 253
            and all(
                label and len(label) <= 63
                and re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?", label)
                for label in domain.split(".")
            )
        )
        allowed_records = {"A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"}
        if not valid_domain:
            print("Invalid domain name.")
            return
        if record not in allowed_records:
            print("Unsupported record type. Choose: " + ", ".join(sorted(allowed_records)))
            return
        executable = shutil.which("dig")
        if not executable:
            print("The dig utility is not installed.")
            print("Install it in Termux with: go get dnsutils")
            return

        print(f"VANGUARD DNS LOOKUP  |  {domain}  |  {record}")
        print("-" * 58)
        try:
            result = subprocess.run(
                [executable, domain, record],
                check=False,
                timeout=15,
            )
            if result.returncode:
                print(f"DNS lookup finished with exit code {result.returncode}.")
        except subprocess.TimeoutExpired:
            print("DNS lookup timed out after 15 seconds.")
        except OSError as exc:
            print(f"Could not start dig: {exc}")
        return

    print(f"{tool.name} is catalogued for {edition}, but its launcher is not implemented yet.")
    print(f"Run 'vanguard {tool.command} help' for platform-specific information.")
