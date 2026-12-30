#!/usr/bin/env python3
"""Read-only planning for the Debian 13 / XLXD 2.7.2 development candidate."""
import argparse
import ipaddress
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

XLXD_REV = "f1169095d2b6358179ef953b58876b20b23d1d7f"
ECHO_REV = "8a54cce758cc81ce593822142a32429b07740193"
PATHS = (
    "/xlxd", "/usr/local/src/xlxd", "/usr/local/src/XLXEcho",
    "/var/www/xlxd", "/var/lib/xlxd-dashboard", "/etc/init.d/xlxd",
    "/etc/init.d/xlxecho", "/etc/systemd/system/xlxd.service.d",
    "/etc/systemd/system/xlxecho.service.d", "/var/log/xlxd.pid",
    "/var/log/xlxd.xml", "/etc/apache2/sites-available/xlxd.conf",
    "/etc/apache2/sites-enabled/xlxd.conf",
)
UNITS = ("xlxd.service", "xlxecho.service", "xlxd-callinghome.service",
         "xlxd-callinghome.timer", "ambed.service", "apache2.service",
         "nginx.service", "certbot.timer")


def valid_callsign(value):
    return re.fullmatch(r"XLX[A-Z0-9]{3}", value) is not None


def valid_hostname(value):
    return (len(value) <= 253 and "." in value and
            all(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", part)
                for part in value.split(".")) and
            not value.split(".")[-1].isdigit())


def valid_email(value):
    # Deliberately conservative single-address input; not proof of deliverability.
    parts = value.split("@")
    return (len(value) <= 254 and len(parts) == 2 and
            re.fullmatch(r"[A-Za-z0-9.!#$%&*+/=?^_`{|}~-]+", parts[0]) is not None
            and not parts[0].startswith(".") and not parts[0].endswith(".")
            and ".." not in parts[0] and valid_hostname(parts[1]))


def valid_text(value, limit):
    return bool(value) and len(value.encode("utf-8")) <= limit and value.isprintable()


def parse_peers(data, callsign, echo_module):
    peers = []
    names = set()
    for n, line in enumerate(data.splitlines(), 1):
        fields = line.split("#", 1)[0].split()
        if not fields:
            continue
        if len(fields) != 3:
            raise ValueError(f"Interlink line {n}: expected three fields")
        name, host, modules = fields
        if name == "ECHO":
            if not echo_module or host != "127.0.0.1" or modules != echo_module:
                raise ValueError(f"Interlink line {n}: conflicting ECHO entry")
        else:
            if not valid_callsign(name) or name == callsign:
                raise ValueError(f"Interlink line {n}: unsupported or self peer")
            try:
                addr = ipaddress.IPv4Address(host)
                host_ok = not (addr.is_loopback or addr.is_unspecified or addr.is_multicast)
            except ValueError:
                host_ok = valid_hostname(host)
            if not host_ok:
                raise ValueError(f"Interlink line {n}: invalid peer address")
            if echo_module and echo_module in modules:
                raise ValueError(f"Interlink line {n}: overlaps reserved Echo module")
        if not re.fullmatch(r"[A-Z]{1,26}", modules) or len(set(modules)) != len(modules):
            raise ValueError(f"Interlink line {n}: invalid module list")
        if name in names:
            raise ValueError(f"Interlink line {n}: duplicate peer")
        names.add(name)
        peers.append((name, host, modules))
    if echo_module and "ECHO" not in names:
        peers.insert(0, ("ECHO", "127.0.0.1", echo_module))
    return peers


def run(*args):
    return subprocess.run(args, text=True, capture_output=True, timeout=10,
                          check=False)


def checked(*args):
    proc = run(*args)
    if proc.returncode:
        raise RuntimeError(f"Read-only check failed: {args[0]}")
    return proc.stdout


def preflight():
    osinfo = platform.freedesktop_os_release()
    if osinfo.get("ID") != "debian" or osinfo.get("VERSION_ID") != "13":
        raise RuntimeError("This candidate requires Debian 13")
    if platform.machine() != "x86_64":
        raise RuntimeError("This candidate requires x86-64")
    if os.geteuid() != 0:
        raise RuntimeError("Run as root on the intended clean VM for complete inspection")
    for tool in ("ip", "systemctl", "pgrep", "ss"):
        if not shutil.which(tool):
            raise RuntimeError(f"Required baseline utility missing: {tool}")
    conflicts = [p for p in PATHS if os.path.lexists(p)]
    for unit in UNITS:
        proc = run("systemctl", "show", "--property=LoadState", "--value", unit)
        # systemctl may return nonzero for a missing unit; trust only explicit not-found.
        if proc.stdout.strip() == "not-found":
            continue
        if proc.returncode or not proc.stdout.strip():
            raise RuntimeError(f"Cannot establish systemd state for {unit}")
        conflicts.append(unit)
    for name in ("xlxd", "xlxecho", "ambed"):
        proc = run("pgrep", "-x", name)
        if proc.returncode == 0:
            conflicts.append(f"running process {name}")
        elif proc.returncode != 1:
            raise RuntimeError(f"Cannot establish process state for {name}")
    if conflicts:
        raise RuntimeError("Existing installation or service detected; clean install blocked: "
                           + ", ".join(conflicts))
    # Inspect occupied sockets, not cloud firewall reachability.
    tcp_ports = {80, 443}
    udp_ports = {30001, 20001, 30051, 10002, 8880, 62030, 42000,
                 21110, 17000, 12345, 12346, 40000, 10001, 10100}
    for flags, reserved in (("-Hlnt", tcp_ports), ("-Hlnu", udp_ports)):
        for line in checked("ss", flags).splitlines():
            fields = line.split()
            if len(fields) < 4:
                raise RuntimeError("Unexpected socket inspection output")
            port = fields[3].rsplit(":", 1)[-1]
            if port.isdigit() and int(port) in reserved:
                raise RuntimeError(f"Expected service port already occupied: {port}")
    addresses = set()
    for iface in json.loads(checked("ip", "-j", "-4", "address", "show", "up", "scope", "global")):
        for entry in iface.get("addr_info", []):
            addr = ipaddress.IPv4Address(entry["local"])
            if not (addr.is_loopback or addr.is_unspecified or addr.is_link_local):
                addresses.add(str(addr))
    if not addresses:
        raise RuntimeError("No assigned non-loopback IPv4 address")
    route = run("ip", "-j", "-4", "route", "get", "1.1.1.1")
    default = None
    if route.returncode == 0:
        rows = json.loads(route.stdout)
        if rows and rows[0].get("prefsrc") in addresses:
            default = rows[0]["prefsrc"]
    mem = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith(("MemTotal:", "SwapTotal:")):
            key, value, *_ = line.split()
            mem[key.rstrip(":")] = int(value)
    free = shutil.disk_usage("/").free
    if free < 5 * 1024**3:
        raise RuntimeError("Less than 5 GiB free on root filesystem (development minimum)")
    return addresses, default, mem, free


def ask(label, default=None, validate=lambda value: True):
    while True:
        suffix = f" [{default}]" if default is not None else ""
        value = input(f"{label}{suffix}: ").strip()
        if not value and default is not None:
            value = default
        if validate(value):
            return value
        print("Invalid choice; please try again.", file=sys.stderr)


def plan(addresses, default, mem, free):
    callsign = ask("Reflector callsign (XLX000 format)", validate=valid_callsign)
    fqdn = ask("Public dashboard DNS name", validate=valid_hostname).lower()
    print("Assigned IPv4 choices:", ", ".join(sorted(addresses)))
    listen = ask("XLXD local IPv4 (not public NAT address)", default, addresses.__contains__)
    echo = ask("Enable Echo (yes/no)", "yes", lambda v: v in ("yes", "no"))
    module = ask("Exclusive Echo module", "E", lambda v: bool(re.fullmatch("[A-Z]", v))) if echo == "yes" else None
    support = ask("Public dashboard support email", validate=valid_email)
    tls = ask("Install Let's Encrypt HTTPS (yes/no)", "yes", lambda v: v in ("yes", "no"))
    if tls == "yes":
        ask("Separate Certbot contact email (not shown in summary)", validate=valid_email)
    mode = ask("CallingHome registration (new/existing/deferred)", "deferred",
               lambda v: v in ("new", "existing", "deferred"))
    country = ask("Directory country", validate=lambda v: valid_text(v, 64))
    comment = ask("Public directory comment", callsign + " Multiprotocol Reflector",
                  lambda v: valid_text(v, 100))
    while True:
        path = ask("Optional existing XLX interlink file (blank for none)", "")
        try:
            peers = parse_peers(Path(path).read_text() if path else "", callsign, module)
            break
        except (OSError, ValueError) as exc:
            print(f"Interlink review failed: {exc}", file=sys.stderr)
    swap = 0
    if not mem["SwapTotal"] and mem["MemTotal"] <= 1024**2:
        if os.path.lexists("/swapfile"):
            raise RuntimeError("Existing inactive /swapfile requires manual review")
        swap = int(ask("New persistent swap size in GiB (0 or 2)", "2", lambda v: v in ("0", "2")))
        if swap and free < 7 * 1024**3:
            raise RuntimeError("Insufficient free space for proposed swap plus 5 GiB reserve")
    summary = {
        "reflector": callsign, "dashboard": f"{'https' if tls == 'yes' else 'http'}://{fqdn}/",
        "local_ipv4": listen, "xlxd_revision": XLXD_REV, "dashboard_source": "dashboard1",
        "build_jobs": 1, "new_swap_gib": swap, "echo_module": module,
        "echo_revision": ECHO_REV if module else None, "support_email": support,
        "certbot": tls == "yes", "callinghome_mode": mode, "country": country,
        "comment": comment, "public_ip_override": "", "json_enabled": False,
        "interlinks": peers,
    }
    print("\nProposed configuration (no changes made):")
    print(json.dumps(summary, indent=2))
    if mode == "existing":
        print("Existing registration key MUST be supplied privately in a later apply stage.")
    elif mode == "new":
        print("New identity requires explicit confirmation before any registration.")
    print("Before installation: verify public DNS, retired aliases, cloud firewall and peer ownership.")
    print("No registration, ACME request, package installation or configuration write was performed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="inspect clean host only")
    group.add_argument("--plan", action="store_true", help="inspect and interactively review configuration")
    args = parser.parse_args()
    try:
        addresses, default, mem, free = preflight()
        print("PASS: baseline clean-host checks; not a release or connectivity certification.")
        print(f"RAM: {mem['MemTotal']//1024} MiB; swap: {mem['SwapTotal']//1024} MiB; free disk: {free//1024**3} GiB")
        if args.plan:
            plan(addresses, default, mem, free)
        return 0
    except (OSError, RuntimeError, ValueError, EOFError, KeyboardInterrupt,
            subprocess.SubprocessError) as exc:
        print(f"STOP: {exc or 'cancelled'}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
