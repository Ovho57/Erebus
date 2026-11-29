"""NEXORA VANGUARD tool catalogue and platform-aware help."""
from __future__ import annotations

import platform
import shutil
import sys
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Tool:
    name: str
    command: str
    department: str
    description: str
    purpose: str
    platforms: tuple[str, ...]
    termux_package: Optional[str]
    linux_package: Optional[str]
    windows_note: str
    usage: str
    safety: str
    executable: Optional[str] = None


TOOLS = [
    Tool("Metasploit Framework", "metasploit", "EXPLOITATION RESEARCH",
         "Framework for validating known vulnerabilities in authorised labs.",
         "Organise controlled security validation and review test results.",
         ("termux", "linux"), None, "metasploit-framework",
         "Use a supported Linux environment or authorised security VM; native Windows setup differs.",
         "Open its official documentation and use only isolated, intentionally vulnerable lab targets.",
         "Do not test public or third-party systems without explicit written permission.", "msfconsole"),
    Tool("Nmap", "nmap", "RECONNAISSANCE",
         "Network discovery and service/version identification.",
         "Inventory hosts and services within an approved scope.",
         ("termux", "linux", "windows"), "nmap", "nmap",
         "Available for Windows from the official Nmap project.",
         "nmap --version  |  nmap --help",
         "Only scan networks and devices you own or are authorised to assess."),
    Tool("Wireshark", "wireshark", "NETWORK ANALYSIS",
         "Graphical network protocol analyser.",
         "Inspect packet captures and troubleshoot network protocols.",
         ("linux", "windows"), None, "wireshark",
         "Use the official Windows installer; GUI capture is not a normal Termux workflow.",
         "Open a saved PCAP in Wireshark; consult Help > About and the user guide.",
         "Capture only traffic you are permitted to inspect; protect captured data."),
    Tool("TShark", "tshark", "NETWORK ANALYSIS",
         "Command-line network protocol analyser from the Wireshark project.",
         "Read and filter authorised packet-capture files.",
         ("linux", "windows"), None, "tshark",
         "Install Wireshark with TShark component selected.",
         "tshark --version  |  tshark --help",
         "Use packet captures you own or are authorised to analyse."),
    Tool("Burp Suite", "burp", "WEB SECURITY",
         "Web application testing proxy and analysis platform.",
         "Review HTTP requests and responses in a test environment.",
         ("linux", "windows"), None, None,
         "Use the official desktop installer; requires a supported Java runtime.",
         "Launch Burp Suite and use its built-in browser against a local training application.",
         "Keep proxy testing inside your own lab or explicitly authorised scope.", "burpsuite"),
    Tool("OWASP ZAP", "zaproxy", "WEB SECURITY",
         "Open-source web application security testing proxy.",
         "Perform manual review and controlled checks on test applications.",
         ("linux", "windows"), None, "zaproxy",
         "Use the official Windows download; desktop GUI support is required.",
         "Start ZAP and follow its Quick Start guide with a local test application.",
         "Automated scans can affect availability; use only approved targets.", "zaproxy"),
    Tool("Gobuster", "gobuster", "WEB SECURITY",
         "Content and resource discovery utility.",
         "Audit routes and content exposure on a web application you control.",
         ("linux",), None, "gobuster",
         "Use WSL or a supported Linux environment if needed.",
         "gobuster --help",
         "Directory discovery can generate traffic; stay within written scope."),
    Tool("FFUF", "ffuf", "WEB SECURITY",
         "Fast web fuzzer for authorised application testing.",
         "Check application routing and input-handling behaviour in a lab.",
         ("linux", "windows"), None, "ffuf",
         "Install from the official project release or supported Go setup.",
         "ffuf -h",
         "Fuzz only applications you own or have permission to test."),
    Tool("Nikto", "nikto", "WEB SECURITY",
         "Web server configuration and known-issue scanner.",
         "Review a controlled web server for common configuration concerns.",
         ("linux",), None, "nikto",
         "Use WSL or a supported Linux environment.",
         "nikto -Help",
         "Scanner traffic may be logged or disruptive; obtain authorisation."),
    Tool("Nuclei", "nuclei", "VULNERABILITY RESEARCH",
         "Template-driven vulnerability and configuration checker.",
         "Run selected checks against approved lab assets.",
         ("linux", "windows"), None, "nuclei",
         "Use the official Windows release or supported Go installation.",
         "nuclei -h",
         "Use trusted templates and restrict checks to approved targets."),
    Tool("SearchSploit", "searchsploit", "VULNERABILITY RESEARCH",
         "Offline search interface for the Exploit-DB archive.",
         "Research public vulnerability references and affected software versions.",
         ("linux",), None, "exploitdb",
         "Use WSL or a supported Linux environment.",
         "searchsploit --help",
         "Treat exploit references as research material; do not run them against real systems."),
    Tool("SQLmap", "sqlmap", "WEB SECURITY",
         "Tool for testing SQL injection exposure in authorised applications.",
         "Validate input-handling weaknesses in intentionally vulnerable labs.",
         ("termux", "linux", "windows"), "sqlmap", "sqlmap",
         "Requires Python; use the official project distribution.",
         "sqlmap -hh",
         "Use only a local training application or explicitly authorised target."),
    Tool("John the Ripper", "john", "PASSWORD AUDITING",
         "Password hash auditing and password-strength assessment suite.",
         "Audit hashes you own or have explicit permission to assess.",
         ("linux", "windows"), None, "john",
         "Use the official Windows build or a supported Linux environment.",
         "john --help",
         "Never use obtained credentials to access accounts or systems."),
    Tool("Hashcat", "hashcat", "PASSWORD AUDITING",
         "Password recovery and hash-auditing utility.",
         "Evaluate password policy using approved test hashes.",
         ("linux", "windows"), None, "hashcat",
         "GPU and driver support varies; consult official installation guidance.",
         "hashcat --help",
         "Only audit hashes you own or are authorised to assess."),
    Tool("Hydra", "hydra", "PASSWORD AUDITING",
         "Network login auditing tool.",
         "Assess authentication controls in a dedicated lab.",
         ("linux",), None, "hydra",
         "Use WSL or a supported Linux environment.",
         "hydra -h",
         "No testing against real accounts or services without explicit written permission."),
    Tool("Aircrack-ng", "aircrack-ng", "WIRELESS SECURITY",
         "Wireless security auditing suite.",
         "Review wireless captures and assess networks in a controlled lab.",
         ("linux",), None, "aircrack-ng",
         "Requires compatible wireless hardware and drivers; WSL may not expose them.",
         "aircrack-ng --help",
         "Only assess wireless networks you own or are explicitly authorised to test."),
    Tool("Kismet", "kismet", "WIRELESS SECURITY",
         "Wireless network discovery and monitoring platform.",
         "Observe authorised wireless lab environments.",
         ("linux",), None, "kismet",
         "Requires compatible wireless hardware and permissions.",
         "kismet --help",
         "Respect privacy and capture only permitted wireless data."),
    Tool("Amass", "amass", "RECONNAISSANCE",
         "Attack-surface mapping and asset discovery framework.",
         "Organise domain and asset inventory for approved assessments.",
         ("linux", "windows"), None, "amass",
         "Use the official Windows release.",
         "amass -h",
         "Limit discovery to domains and assets included in the approved scope."),
    Tool("Ghidra", "ghidra", "REVERSE ENGINEERING",
         "Software reverse-engineering suite.",
         "Analyse binaries for defensive research and secure code review.",
         ("linux", "windows"), None, None,
         "Use the official desktop distribution; requires a supported Java runtime.",
         "Launch Ghidra and consult its Help menu and bundled documentation.",
         "Analyse software you own or are authorised to examine.", "ghidra"),
    Tool("YARA", "yara", "MALWARE ANALYSIS",
         "Pattern-matching tool for classifying files with YARA rules.",
         "Identify known patterns in files during defensive analysis.",
         ("linux", "windows"), None, "yara",
         "Use official releases or a supported package manager.",
         "yara --help",
         "Use trusted rules and treat matches as leads, not proof of malware."),
    Tool("Trivy", "trivy", "VULNERABILITY RESEARCH",
         "Scanner for vulnerabilities and misconfigurations in software artifacts.",
         "Review dependencies, container images and project configurations.",
         ("linux", "windows"), None, "trivy",
         "Use the official Windows release.",
         "trivy --help",
         "Scan assets you own or are authorised to assess."),
    Tool("testssl.sh", "testssl", "WEB SECURITY",
         "Checks TLS/SSL configuration and supported protocol settings.",
         "Review HTTPS configuration on approved servers.",
         ("linux",), None, "testssl.sh",
         "Use WSL or a supported Linux environment.",
         "testssl.sh --help",
         "Only assess servers within your authorised scope."),
    Tool("Netcat", "nc", "NETWORK UTILITIES",
         "Simple network connection and data utility.",
         "Troubleshoot connectivity in a controlled environment.",
         ("termux", "linux", "windows"), "netcat-openbsd", "netcat-openbsd",
         "Use a trusted Windows build or WSL.",
         "nc -h",
         "Use only against systems and services you are permitted to access."),
    Tool("CyberChef", "cyberchef", "ANALYSIS",
         "Browser-based data transformation and decoding workbench.",
         "Decode, transform and inspect data during investigations.",
         ("linux", "windows", "termux"), None, None,
         "Use the official browser-based version or self-hosted release.",
         "Open the CyberChef web application and select a recipe.",
         "Do not paste secrets or personal data into public instances.", "cyberchef"),
]


def _platform() -> str:
    if "ANDROID_ROOT" in __import__("os").environ or "com.termux" in sys.prefix:
        return "termux"
    if platform.system().lower() == "windows":
        return "windows"
    if platform.system().lower() == "linux":
        return "linux"
    return platform.system().lower()


def _heading(text: str) -> None:
    print("\033[1;96m")
    print("  NEXORA VANGUARD")
    print("  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"  {text}")
    print("\033[0m")


def _status(tool: Tool, current: str) -> str:
    if current not in tool.platforms:
        return "UNSUPPORTED"
    return "INSTALLED" if shutil.which(tool.executable or tool.command) else "NOT INSTALLED"


def _table(items: list[Tool], current: str) -> None:
    _heading("RED TEAM TOOLKIT")
    print(f"  Edition: {current.upper()}  |  Tools: {len(items)}")
    print()
    widths = (20, 25, 16)
    print(f"  {'COMMAND':<{widths[0]}} {'TOOL':<{widths[1]}} {'STATUS':<{widths[2]}} DESCRIPTION")
    print("  " + "-" * 105)
    for tool in items:
        command = "vanguard " + tool.command
        print(f"  {command:<{widths[0]}} {tool.name:<{widths[1]}} {_status(tool, current):<{widths[2]}} {tool.description}")
    print()
    print("  Details: vanguard TOOL help")
    print("  Example: vanguard nmap help")
    print("  Status means available on this device; it does not imply the tool is ready to use.")


def _detail(tool: Tool, current: str) -> None:
    _heading(tool.name.upper())
    status = _status(tool, current)
    print(f"  Command       : vanguard {tool.command}")
    print(f"  Department    : {tool.department.title()}")
    print(f"  Current edition: {current.upper()}")
    print(f"  Availability  : {status}")
    print()
    print("  DESCRIPTION")
    print(f"  {tool.description}")
    print()
    print("  WHAT IT IS USED FOR")
    print(f"  {tool.purpose}")
    print()
    print("  PLATFORM SUPPORT")
    print("  Supported editions: " + ", ".join(p.upper() for p in tool.platforms))
    print("  Termux package : " + (tool.termux_package or "No native package listed"))
    print("  Linux package  : " + (tool.linux_package or "Use official project instructions"))
    print(f"  Windows notes  : {tool.windows_note}")
    print()
    print("  BASIC USAGE / HELP")
    print(f"  {tool.usage}")
    print()
    print("  SAFETY")
    print(f"  {tool.safety}")
    print()
    print("  VANGUARD currently provides catalogue and compatibility help.")
    print("  Tool installation and launch integration will be added individually.")


def run(args: list[str]) -> None:
    current = _platform()
    if not args or args[0].lower() in ("help", "--help", "-h"):
        _table(TOOLS, current)
        return

    command = args[0].lower()
    if command in ("tools", "list") and len(args) == 1:
        _table(TOOLS, current)
        return

    tool = next((item for item in TOOLS if item.command == command), None)
    if tool is None:
        print(f"Unknown VANGUARD tool: {command}")
        print("Run: vanguard help")
        return

    if len(args) == 2 and args[1].lower() in ("help", "--help", "-h"):
        _detail(tool, current)
        return

    print(f"{tool.name} is catalogued but its launcher is not implemented yet.")
    print(f"Run 'vanguard {tool.command} help' for tool information.")
