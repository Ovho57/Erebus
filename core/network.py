"""Wi-Fi and network diagnostics for NEXORA (Termux/Linux)."""
from __future__ import annotations
import json
import re
import shutil
import socket
import subprocess
from pathlib import Path


def _command(args, timeout=5):
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _route():
    output = _command(["ip", "route", "show", "default"])
    match = re.search(r"default via (\S+)(?: dev (\S+))?", output)
    return (match.group(1), match.group(2) or "unknown") if match else ("Unavailable", "unknown")


def _addresses():
    output = _command(["ip", "-o", "-4", "addr", "show", "scope", "global"])
    found = []
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[2] == "inet":
            found.append((parts[1], parts[3]))
    return found


def _dns_servers():
    values = []
    if shutil.which("getprop"):
        for key in ("net.dns1", "net.dns2", "net.dns3", "net.dns4"):
            value = _command(["getprop", key])
            if value and value not in values:
                values.append(value)
    try:
        for line in Path("/etc/resolv.conf").read_text(errors="replace").splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0] == "nameserver" and parts[1] not in values:
                values.append(parts[1])
    except OSError:
        pass
    return values


def _ssid():
    executable = shutil.which("termux-wifi-connectioninfo")
    if not executable:
        return "Unavailable (Termux:API not installed)"
    output = _command([executable])
    try:
        data = json.loads(output)
        return str(data.get("ssid") or "Hidden / unavailable")
    except (ValueError, AttributeError):
        return "Unavailable (check Termux:API permissions)"


def _device_rows():
    """Read the OS neighbour cache only; this does not probe or scan devices."""
    rows = {}
    try:
        lines = Path("/proc/net/arp").read_text(errors="replace").splitlines()[1:]
        for line in lines:
            parts = line.split()
            if len(parts) >= 6 and parts[2] != "0x0":
                rows[parts[0]] = (parts[0], parts[3], parts[5])
    except OSError:
        pass
    for line in _command(["ip", "neigh", "show"]).splitlines():
        parts = line.split()
        if not parts:
            continue
        ip = parts[0]
        state = parts[-1] if parts[-1] in {"REACHABLE", "STALE", "DELAY", "PROBE", "PERMANENT", "FAILED", "INCOMPLETE"} else "cached"
        mac = "Unknown"
        if "lladdr" in parts and parts.index("lladdr") + 1 < len(parts):
            mac = parts[parts.index("lladdr") + 1]
        if state not in {"FAILED", "INCOMPLETE"}:
            rows[ip] = (ip, mac, state)
    return sorted(rows.values(), key=lambda row: row[0])


def _wifi_scan():
    """Display nearby access points returned by Android through Termux:API."""
    executable = shutil.which("termux-wifi-scaninfo")
    if not executable:
        print("Wi-Fi scanning needs Termux:API.")
        print("Install the Termux:API Android app and run: pkg install termux-api")
        return

    try:
        result = subprocess.run(
            [executable], capture_output=True, text=True, timeout=15, check=False
        )
    except subprocess.TimeoutExpired:
        print("Wi-Fi scan timed out. Try again in a moment.")
        return
    except OSError as exc:
        print("Could not start the Wi-Fi scan:", exc)
        return

    output = result.stdout.strip()
    if result.returncode != 0 or not output:
        detail = result.stderr.strip() or output or "No response from Termux:API."
        print("Wi-Fi scan unavailable:", detail)
        print("Check that Termux:API is installed and Android permissions are granted.")
        return

    try:
        networks = json.loads(output)
    except ValueError:
        print("Wi-Fi scan returned data in an unexpected format.")
        return

    if not isinstance(networks, list):
        print("Wi-Fi scan returned an unexpected response.")
        return
    if not networks:
        print("No access points returned.")
        print("Enable Wi-Fi and Android Location, grant Termux:API location permission, then retry.")
        return

    networks.sort(
        key=lambda item: item.get("rssi", -999) if isinstance(item, dict) else -999,
        reverse=True,
    )
    print("NEXORA — NEARBY WI-FI NETWORKS")
    print("-" * 76)
    print(f"{'SSID':<28} {'SIGNAL':>8} {'FREQUENCY':>12}  SECURITY")
    print("-" * 76)
    for item in networks:
        if not isinstance(item, dict):
            continue
        ssid = str(item.get("ssid") or "<hidden>")
        if len(ssid) > 27:
            ssid = ssid[:24] + "..."
        rssi = item.get("rssi")
        signal = f"{rssi} dBm" if isinstance(rssi, (int, float)) else "?"
        frequency = item.get("frequency")
        freq_text = f"{frequency} MHz" if frequency else "?"
        security = str(item.get("capabilities") or "Unknown")
        print(f"{ssid:<28} {signal:>8} {freq_text:>12}  {security}")
    print("-" * 76)
    print(f"Access points found: {len(networks)}")
    print("Scan results are supplied by Android; hidden networks may not show their SSID.")


def run_wifi(args):
    action = args[0].lower() if args else "help"
    if action == "help":
        print("NEXORA Wi-Fi commands")
        print("  wifi status          Show Wi-Fi and interface status")
        print("  wifi scan             Scan nearby Wi-Fi access points")
        print("  wifi info            Show SSID, local IP, gateway and DNS")
        print("  wifi ip              Show local IPv4 addresses")
        print("  wifi gateway         Show the default router address")
        print("  wifi dns             Show configured DNS servers")
        print("  wifi devices         Show devices already present in the neighbour cache")
        print("  wifi devices count   Count cached visible devices")
        print("Device visibility depends on Android, router settings and recent network traffic.")
        return
    if action == "scan":
        _wifi_scan()
        return
    if action == "status":
        gateway, interface = _route()
        print("Wi-Fi interface :", interface)
        print("Default gateway :", gateway)
        print("IPv4 addresses  :", len(_addresses()))
        print("SSID            :", _ssid())
        return
    if action in {"info", "ip", "gateway", "dns"}:
        gateway, interface = _route()
        if action in {"info", "ip"}:
            print("LOCAL IP ADDRESSES")
            addresses = _addresses()
            for name, address in addresses:
                print(f"  {name:<12} {address}")
            if not addresses:
                print("  Unavailable (check Android permissions and the ip command).")
        if action in {"info", "gateway"}:
            print("Gateway         :", gateway)
            print("Interface       :", interface)
        if action == "info":
            print("SSID            :", _ssid())
        if action in {"info", "dns"}:
            servers = _dns_servers()
            print("DNS SERVERS")
            print("\n".join("  " + item for item in servers) if servers else "  Unavailable")
        return
    if action == "devices":
        rows = _device_rows()
        if len(args) > 1 and args[1].lower() == "count":
            print(f"Cached visible devices: {len(rows)}")
            return
        print("NEXORA — WIFI NEIGHBOUR CACHE")
        print("-" * 58)
        print(f"{'IP ADDRESS':<18} {'MAC ADDRESS':<20} STATE")
        for ip, mac, state in rows:
            print(f"{ip:<18} {mac:<20} {state}")
        print("-" * 58)
        print(f"Cached entries: {len(rows)}")
        print("Passive cache only; this may not include every device connected to the router.")
        if not rows:
            print("No neighbour entries are cached, or Android restricts access.")
        return
    raise ValueError("Usage: wifi help|scan|status|info|ip|gateway|dns|devices [count]")


def run_net(args):
    action = args[0].lower() if args else "help"
    if action == "help":
        print("NEXORA network commands")
        print("  net status              Show local network summary")
        print("  net internet            Test basic internet connectivity")
        print("  net ping HOST           Send a small ICMP ping test, if supported")
        print("  net dns DOMAIN          Resolve a domain name")
        print("  net route               Show the routing table")
        print("  net interfaces          List network interfaces")
        return
    if action == "status":
        gateway, interface = _route()
        print("Network interface :", interface)
        print("Gateway           :", gateway)
        print("Local addresses   :", ", ".join(address for _, address in _addresses()) or "Unavailable")
        print("DNS servers       :", ", ".join(_dns_servers()) or "Unavailable")
        return
    if action == "internet":
        try:
            with socket.create_connection(("1.1.1.1", 443), timeout=4):
                print("Internet connection: reachable (TCP 443)")
        except OSError as exc:
            print("Internet connection: unavailable")
            print("Reason:", exc)
        return
    if action == "dns":
        if len(args) != 2:
            raise ValueError("Usage: net dns DOMAIN")
        try:
            results = sorted({item[4][0] for item in socket.getaddrinfo(args[1], None)})
            print(f"DNS results for {args[1]}:")
            for address in results:
                print(" ", address)
        except socket.gaierror as exc:
            print(f"DNS lookup failed: {exc}")
        return
    if action == "ping":
        if len(args) != 2:
            raise ValueError("Usage: net ping HOST")
        executable = shutil.which("ping")
        if not executable:
            print("The ping command is not installed.")
            return
        result = subprocess.run([executable, "-c", "4", "-W", "2", args[1]], check=False)
        if result.returncode:
            print("Ping did not complete; ICMP may be restricted.")
        return
    if action == "route":
        print(_command(["ip", "route", "show"]) or "Routing table unavailable.")
        return
    if action == "interfaces":
        print(_command(["ip", "-brief", "address"]) or "Interface details unavailable.")
        return
    raise ValueError("Usage: net help|status|internet|ping HOST|dns DOMAIN|route|interfaces")


def run_router(args):
    action = args[0].lower() if args else "help"
    if action == "help":
        print("NEXORA router commands")
        print("  router info    Show detected gateway and interface")
        print("  router page    Show the local router address (does not sign in)")
        return
    gateway, interface = _route()
    if action == "info":
        print("Gateway   :", gateway)
        print("Interface :", interface)
        print("Further router details may not be exposed by Android.")
        return
    if action == "page":
        if gateway == "Unavailable":
            print("Router page unavailable: no default gateway was detected.")
        else:
            print("Router management address (if enabled):")
            print(f"http://{gateway}")
            print("Normal router authentication is still required.")
        return
    raise ValueError("Usage: router help|info|page")
