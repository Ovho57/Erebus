"""NEXORA Sentinel: defensive, read-only workspace security checks."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import time
import urllib.error
import urllib.request
from pathlib import Path

BASELINE = Path.home() / "nexora-home" / ".nexora_sentinel_baseline.json"
CHUNK_SIZE = 1024 * 1024
MAX_FILES = 20000

def _digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def _workspace_files(root: Path):
    root = root.resolve()
    count = 0
    for base, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not (Path(base) / d).is_symlink())
        for name in sorted(files):
            path = Path(base) / name
            if path == BASELINE or path.is_symlink():
                continue
            count += 1
            if count > MAX_FILES:
                raise ValueError(f"Scan stopped: workspace exceeds {MAX_FILES} files.")
            yield path

def _heading(section: str) -> None:
    # Bright cyan is Sentinel's own identity colour; bold makes the title stand out.
    print("\033[1;96m")
    print("  NEXORA SENTINEL")
    print("  ━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"  {section}")
    print("\033[0m")

def status(workspace: Path) -> None:
    usage = shutil.disk_usage(workspace)
    _heading("SECURITY STATUS")
    print(f"Platform       : {platform.system()} {platform.release()}")
    print(f"Python         : {platform.python_version()}")
    print(f"Workspace      : {workspace}")
    print(f"Workspace free : {usage.free // (1024 * 1024)} MB")
    print(f"Baseline       : {'present' if BASELINE.is_file() else 'not created'}")
    print("Mode           : local defensive checks; no network probing")

def integrity_init(workspace: Path) -> None:
    root = workspace.resolve()
    records = {}
    errors = []
    for path in _workspace_files(root):
        try:
            records[path.relative_to(root).as_posix()] = _digest(path)
        except OSError as exc:
            errors.append(f"{path.name}: {exc}")
    data = {
        "format": 1,
        "root": str(root),
        "created_at": int(time.time()),
        "algorithm": "sha256",
        "files": records,
    }
    BASELINE.parent.mkdir(parents=True, exist_ok=True)
    temporary = BASELINE.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temporary.replace(BASELINE)
    print(f"Integrity baseline created: {len(records)} files")
    print(f"Saved at: {BASELINE}")
    for error in errors[:10]:
        print("WARN:", error)
    if len(errors) > 10:
        print(f"... and {len(errors)-10} more read errors")

def integrity_check(workspace: Path) -> None:
    if not BASELINE.is_file():
        raise ValueError("No baseline yet. Run: sentinel integrity init")
    try:
        data = json.loads(BASELINE.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"Cannot read integrity baseline: {exc}") from exc
    root = workspace.resolve()
    if data.get("root") != str(root):
        raise ValueError("Baseline belongs to a different workspace.")
    expected = data.get("files", {})
    current = {}
    errors = []
    for path in _workspace_files(root):
        try:
            current[path.relative_to(root).as_posix()] = _digest(path)
        except OSError as exc:
            errors.append(f"{path.name}: {exc}")
    added = sorted(current.keys() - expected.keys())
    missing = sorted(expected.keys() - current.keys())
    changed = sorted(name for name in current.keys() & expected.keys()
                     if current[name] != expected[name])
    _heading("INTEGRITY CHECK")
    print(f"Unchanged : {len(current) - len(added) - len(changed)}")
    print(f"Modified  : {len(changed)}")
    print(f"Added     : {len(added)}")
    print(f"Missing   : {len(missing)}")
    for label, items in (("MODIFIED", changed), ("ADDED", added), ("MISSING", missing)):
        for name in items[:30]:
            print(f"{label}: {name}")
        if len(items) > 30:
            print(f"{label}: ... and {len(items)-30} more")
    for error in errors[:10]:
        print("WARN:", error)
    if not (added or missing or changed or errors):
        print("Result: workspace matches the saved baseline.")
    elif added or missing or changed:
        print("Result: differences found. Review them; a difference is not automatically malicious.")

def audit(workspace: Path) -> None:
    root = workspace.resolve()
    files = 0
    dirs = 0
    executable = []
    large = []
    errors = []
    for base, names, filenames in os.walk(root, followlinks=False):
        dirs += len([n for n in names if not (Path(base) / n).is_symlink()])
        for name in filenames:
            path = Path(base) / name
            if path == BASELINE or path.is_symlink():
                continue
            try:
                info = path.stat()
                files += 1
                if info.st_mode & 0o111:
                    executable.append(path.relative_to(root).as_posix())
                if info.st_size >= 50 * 1024 * 1024:
                    large.append((info.st_size, path.relative_to(root).as_posix()))
            except OSError as exc:
                errors.append(f"{name}: {exc}")
    _heading("WORKSPACE AUDIT")
    print(f"Directories : {dirs}")
    print(f"Files       : {files}")
    print(f"Executable files: {len(executable)}")
    for name in executable[:20]:
        print("EXECUTABLE:", name)
    print(f"Large files (50 MB+): {len(large)}")
    for size, name in sorted(large, reverse=True)[:20]:
        print(f"LARGE: {size // (1024*1024)} MB  {name}")
    for error in errors[:10]:
        print("WARN:", error)
    print("Note: these are inventory findings, not malware verdicts.")


TOOL_CATALOG = [
    ("FILE & SYSTEM SECURITY", [
        ("File Integrity", "Detect files that have been modified, added, or removed."),
        ("Permission Auditor", "Review accessible files for potentially risky permissions."),
        ("File Scanner", "Find files by extension, type, and selected characteristics."),
        ("Directory Auditor", "Inspect folders and their contents."),
        ("System Information", "Display available operating-system and device information."),
    ]),
    ("PROCESS MONITORING", [
        ("Process Viewer", "List processes visible to the current user."),
        ("Resource Monitor", "Inspect available CPU and memory statistics."),
        ("Process Watch", "Record and review changes in visible processes."),
        ("Startup Auditor", "Review startup configuration locations that are accessible."),
    ]),
    ("NETWORK SECURITY", [
        ("Network Inspector", "Display local network interfaces and IP configuration."),
        ("Connection Monitor", "Inspect network connections visible to the device."),
        ("DNS Inspector", "Review DNS lookup results."),
        ("Network Inventory", "Inventory devices on networks you are authorised to assess."),
        ("Traffic Analyzer", "Review permitted network traffic metadata."),
    ]),
    ("LOG ANALYSIS", [
        ("Log Reader", "Read and filter logs that the user is permitted to access."),
        ("Failed Login Monitor", "Find repeated authentication failures in available logs."),
        ("Event Timeline", "Arrange recorded security events by time."),
        ("Log Anomaly Detector", "Flag unusual log patterns for investigation."),
    ]),
    ("THREAT DETECTION", [
        ("Hash Checker", "Calculate file hashes such as SHA-256."),
        ("IOC Checker", "Compare indicators with trusted threat-intelligence sources."),
        ("Suspicious File Detector", "Flag files for further defensive review."),
        ("YARA Scanner", "Scan files using selected defensive YARA rules."),
        ("Threat Report", "Summarise findings for an investigation."),
    ]),
    ("VULNERABILITY MANAGEMENT", [
        ("Configuration Auditor", "Review selected security configuration settings."),
        ("Dependency Checker", "Identify outdated project dependencies."),
        ("CVE Lookup", "Look up publicly documented vulnerability information."),
        ("Security Checklist", "Review basic system-hardening recommendations."),
    ]),
    ("INCIDENT RESPONSE", [
        ("Incident Recorder", "Create and maintain incident records."),
        ("Evidence Collector", "Collect authorised system information for review."),
        ("Incident Timeline", "Build a timeline from recorded incident events."),
        ("Quarantine Manager", "Isolate selected files with explicit confirmation."),
        ("Report Generator", "Create readable incident reports."),
    ]),
    ("SECURITY INTELLIGENCE", [
        ("IP Reputation", "Check IP addresses against trusted intelligence sources."),
        ("Domain Reputation", "Review reputation information for domains."),
        ("Hash Reputation", "Look up file hashes in trusted sources."),
        ("Threat Feed Reader", "Read configured threat-intelligence feeds."),
        ("MITRE ATT&CK Reference", "Browse documented techniques to understand defensive coverage."),
    ]),
]


def hash_reputation(args: list[str], workspace: Path) -> None:
    """Hash a local file and optionally look up its hash with VirusTotal."""
    if len(args) != 1:
        raise ValueError("Usage: sentinel hash reputation FILE")

    root = workspace.resolve()
    supplied = Path(args[0]).expanduser()
    path = (supplied if supplied.is_absolute() else root / supplied).resolve()

    try:
        path.relative_to(root)
    except ValueError as exc:
        raise ValueError("For safety, hash reputation only accepts files inside ~/nexora-home.") from exc

    if path.is_symlink() or not path.is_file():
        raise ValueError("File not found, not a regular file, or symbolic links are not supported.")

    digest = _digest(path)
    _heading("HASH REPUTATION")
    print(f"File   : {path.relative_to(root)}")
    print(f"SHA256 : {digest}")

    api_key = os.environ.get("VT_API_KEY", "").strip()
    if not api_key:
        print("Reputation: NOT CHECKED")
        print("Reason: VirusTotal API key is not configured.")
        print("Set VT_API_KEY in your Termux session to enable hash-only lookups.")
        print("No file contents were uploaded.")
        return

    request = urllib.request.Request(
        f"https://www.virustotal.com/api/v3/files/{digest}",
        headers={"x-apikey": api_key, "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            print("Reputation: NO RECORD FOUND")
            print("This does not prove the file is safe.")
            return
        if exc.code == 401:
            raise ValueError("VirusTotal rejected the API key. Check VT_API_KEY.") from exc
        if exc.code == 429:
            raise ValueError("VirusTotal rate limit reached. Try again later.") from exc
        raise ValueError(f"VirusTotal lookup failed with HTTP {exc.code}.") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ValueError(f"Could not reach VirusTotal: {exc}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("VirusTotal returned an unreadable response.") from exc

    attributes = result.get("data", {}).get("attributes", {})
    stats = attributes.get("last_analysis_stats", {})
    print("Source : VirusTotal")
    print(f"Malicious : {stats.get('malicious', 0)}")
    print(f"Suspicious: {stats.get('suspicious', 0)}")
    print(f"Undetected: {stats.get('undetected', 0)}")
    print(f"Harmless  : {stats.get('harmless', 0)}")
    print("Note: detections are signals for investigation, not a definitive verdict.")
    print("Only the file hash was queried; file contents were not uploaded.")

def tools_catalog() -> None:
    _heading("BLUE TEAM TOOLBOX")
    total = sum(len(items) for _, items in TOOL_CATALOG)
    print(f"  {len(TOOL_CATALOG)} departments  |  {total} planned tools")
    print("  Tool catalogue only — individual commands are coming later.")
    for department, items in TOOL_CATALOG:
        print()
        print(f"  \033[1;96m[{department}]\033[0m")
        for name, description in items:
            print(f"    \033[1m{name}\033[0m")
            print(f"      {description}")

def run(args: list[str], workspace: Path) -> None:
    if not args or args[0] in ("help", "--help"):
        print("NEXORA SENTINEL — defensive workspace tools")
        print("  sentinel tools              Show the complete Blue Team toolbox")
        print("  sentinel status             Show security environment")
        print("  sentinel audit              Inventory workspace files")
        print("  sentinel integrity init     Save SHA-256 file baseline")
        print("  sentinel integrity check    Compare files with baseline")
        print("  sentinel hash reputation FILE  Calculate SHA-256 and check reputation")
        print("All checks are local and limited to ~/nexora-home.")
        return
    action = args[0].lower()
    if action == "tools" and len(args) == 1:
        tools_catalog()
        return
    if action == "status" and len(args) == 1:
        status(workspace)
    elif action == "audit" and len(args) == 1:
        audit(workspace)
    elif action == "integrity" and len(args) == 2 and args[1] == "init":
        integrity_init(workspace)
    elif action == "integrity" and len(args) == 2 and args[1] == "check":
        integrity_check(workspace)
    elif action == "hash" and len(args) == 3 and args[1].lower() == "reputation":
        hash_reputation(args[2:], workspace)
    else:
        raise ValueError("Usage: sentinel status|audit|integrity init|check|hash reputation FILE")
