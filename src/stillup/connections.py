"""Per-application active network connections, risk assessment, and live throughput sampler."""

from __future__ import annotations

import hashlib
import ipaddress
import platform
import re
import socket
import subprocess
import threading
import time
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

import psutil

from stillup.diagnostics import resolve_hostname_cached, schedule_rdns_lookup

_RISK_SEVERITY = {"normal": 0, "info": 1, "warn": 2, "high": 3}

_PORT_SERVICES: dict[int, str] = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    123: "NTP",
    443: "HTTPS",
    445: "SMB",
    465: "SMTP",
    587: "SMTP",
    993: "IMAPS",
    1194: "VPN",
    1337: "Flagged",
    1433: "DB",
    3306: "DB",
    3389: "RDP",
    3478: "STUN",
    3479: "STUN",
    4444: "Flagged",
    5432: "DB",
    5555: "Flagged",
    5900: "VNC",
    6379: "DB",
    6667: "IRC",
    6697: "IRC",
    9001: "Tor",
    9050: "Tor",
    9150: "Tor",
    27017: "DB",
    31337: "Flagged",
    51820: "VPN",
}

_HIGH_RISK_PORTS = frozenset({4444, 1337, 31337, 5555})
_WARN_SUSPICIOUS_PORTS = frozenset({6667, 6697, 9001, 9050, 9150})
_CLEARTEXT_WARN_PORTS = frozenset({21, 23})
_CLEARTEXT_INFO_PORTS = frozenset({80})
_WILDCARD_IPS = frozenset({"0.0.0.0", "::", "*", ""})
_TEMP_PATH_MARKERS = (
    "/tmp/",
    "/var/tmp/",
    "/dev/shm/",
    "/appdata/local/temp/",
    "/windows/temp/",
    "/downloads/",
)
_CGNAT_NETWORK = ipaddress.IPv4Network("100.64.0.0/10")


@dataclass(slots=True)
class SocketConnectionDetail:
    """Detailed metadata and risk assessment for a single active socket."""

    pid: int | None
    process_name: str
    exe_path: str | None
    username: str | None
    protocol: str  # "TCP" | "UDP" | "OTHER"
    status: str
    local_ip: str | None
    local_port: int | None
    remote_ip: str | None
    remote_port: int | None
    remote_hostname: str | None
    service: str
    direction: str  # "listening" | "outbound" | "inbound" | "local"
    zone: str  # "loopback" | "lan" | "cgnat" | "wan" | "listening"
    risk_level: str  # "normal" | "info" | "warn" | "high"
    risk_reasons: list[str] = field(default_factory=list)


def serialize_socket_detail(detail: SocketConnectionDetail) -> dict[str, Any]:
    """Convert a SocketConnectionDetail dataclass into a JSON-serializable dict."""
    return asdict(detail)


@dataclass(slots=True)
class AppNetworkUsage:
    """Aggregated active network connections for a single process."""

    pid: int | None
    name: str
    established_count: int
    total_connections: int
    remote_endpoints: list[str]
    protocols: list[str]
    exe_path: str | None = None
    username: str | None = None
    tcp_count: int = 0
    udp_count: int = 0
    listening_count: int = 0
    external_ip_count: int = 0
    local_ports: list[int] = field(default_factory=list)
    remote_ports: list[int] = field(default_factory=list)
    services: list[str] = field(default_factory=list)
    risk_level: str = "normal"
    risk_reasons: list[str] = field(default_factory=list)
    io_read_bps: float | None = None
    io_write_bps: float | None = None
    connections: list[SocketConnectionDetail] = field(default_factory=list)


@dataclass(slots=True)
class NetworkActivitySnapshot:
    """Point-in-time snapshot of system throughput and active network apps."""

    timestamp_utc: str
    download_bps: float | None
    upload_bps: float | None
    apps: list[AppNetworkUsage]
    total_active_connections: int
    access_denied_count: int
    tcp_total: int = 0
    udp_total: int = 0
    listening_total: int = 0
    external_ips_total: int = 0
    flagged_apps_count: int = 0
    connections: list[SocketConnectionDetail] = field(default_factory=list)


def format_rate(bps: float | None) -> str:
    """Format a byte-per-second rate into a human-readable string."""
    if bps is None:
        return "—"
    value = max(0.0, float(bps))
    for unit in ("B/s", "KB/s", "MB/s", "GB/s"):
        if value < 1024.0 or unit == "GB/s":
            return f"{value:.0f} {unit}" if unit == "B/s" else f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{value:.1f} GB/s"


def identify_port_service(port: int | None, protocol: str = "TCP") -> str:
    """Map a well-known port and protocol to a human-readable service label."""
    if port is None or port <= 0:
        return ""
    if port == 443:
        return "QUIC" if protocol.upper() == "UDP" else "HTTPS"
    return _PORT_SERVICES.get(port, "")


def classify_connection_zone(ip: str | None, is_listening: bool = False) -> str:
    """Classify an IP address into listening, loopback, lan, cgnat, or wan."""
    if is_listening:
        return "listening"
    if not ip:
        return "loopback"
    cleaned = ip.split("%", 1)[0].strip()
    if not cleaned:
        return "loopback"
    try:
        addr = ipaddress.ip_address(cleaned)
        if addr.is_loopback or addr.is_unspecified:
            return "loopback"
        if isinstance(addr, ipaddress.IPv4Address) and addr in _CGNAT_NETWORK:
            return "cgnat"
        if addr.is_private or addr.is_link_local:
            return "lan"
        return "wan"
    except ValueError:
        if cleaned in ("127.0.0.1", "::1", "0.0.0.0", "::"):
            return "loopback"
        return "wan"


def _max_risk(current: str, candidate: str) -> str:
    if _RISK_SEVERITY.get(candidate, 0) > _RISK_SEVERITY.get(current, 0):
        return candidate
    return current


def assess_connection_risk(
    exe_path: str | None,
    process_name: str,
    protocol: str,
    status: str,
    local_ip: str | None,
    local_port: int | None,
    remote_ip: str | None,
    remote_port: int | None,
    zone: str,
) -> tuple[str, list[str]]:
    """Evaluate local heuristics on a single socket and return (risk_level, risk_reasons)."""
    risk_level = "normal"
    reasons: list[str] = []

    if exe_path:
        norm_exe = exe_path.replace("\\", "/").lower()
        if any(marker in norm_exe for marker in _TEMP_PATH_MARKERS):
            reasons.append("temp_exec")
            risk_level = _max_risk(risk_level, "high")

    ports_to_check = [p for p in (remote_port, local_port) if p is not None and p > 0]
    if any(p in _HIGH_RISK_PORTS for p in ports_to_check):
        reasons.append("suspicious_port")
        risk_level = _max_risk(risk_level, "high")
    elif any(p in _WARN_SUSPICIOUS_PORTS for p in ports_to_check):
        reasons.append("suspicious_port")
        risk_level = _max_risk(risk_level, "warn")

    if remote_port is not None and zone != "loopback":
        if remote_port in _CLEARTEXT_WARN_PORTS:
            reasons.append("cleartext_port")
            risk_level = _max_risk(risk_level, "warn")
        elif remote_port in _CLEARTEXT_INFO_PORTS:
            reasons.append("cleartext_port")
            risk_level = _max_risk(risk_level, "info")

    is_listen = status.upper() == "LISTEN" or zone == "listening"
    if is_listen:
        cleaned_local = (local_ip or "").split("%", 1)[0].strip()
        if cleaned_local in _WILDCARD_IPS or local_ip is None:
            reasons.append("exposed_listen")
            risk_level = _max_risk(risk_level, "warn")

    if process_name in ("Unknown", ""):
        reasons.append("unknown_process")
        risk_level = _max_risk(risk_level, "warn")
    elif process_name == "System / Protected":
        reasons.append("unknown_process")
        risk_level = _max_risk(risk_level, "info")

    return risk_level, reasons


def _is_loopback_or_unspecified(ip: str) -> bool:
    """Return True if *ip* is loopback (127.x / ::1) or unspecified (0.0.0.0 / ::)."""
    cleaned = ip.split("%", 1)[0].strip()
    if not cleaned:
        return True
    try:
        addr = ipaddress.ip_address(cleaned)
        return addr.is_loopback or addr.is_unspecified
    except ValueError:
        return cleaned in ("0.0.0.0", "::", "127.0.0.1", "::1")


def _proto_label(sock_type: int) -> str:
    if sock_type == socket.SOCK_STREAM:
        return "TCP"
    if sock_type == socket.SOCK_DGRAM:
        return "UDP"
    return "OTHER"


def _resolve_process_meta(
    pid: int | None,
    cache: dict[int | None, tuple[str, str | None, str | None]],
) -> tuple[str, str | None, str | None, bool]:
    """Resolve (name, exe_path, username, access_denied) by PID with caching."""
    if pid in cache:
        name, exe_path, username = cache[pid]
        return name, exe_path, username, False
    if pid is None or pid == 0:
        entry = ("System Idle / Kernel", None, None)
        cache[pid] = entry
        return entry[0], entry[1], entry[2], False
    try:
        proc = psutil.Process(pid)
        name = proc.name() or f"PID {pid}"
        exe_path: str | None = None
        username: str | None = None
        try:
            exe_fn = getattr(proc, "exe", None)
            if callable(exe_fn):
                exe_path = exe_fn() or None
        except (psutil.AccessDenied, psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
            exe_path = None
        try:
            user_fn = getattr(proc, "username", None)
            if callable(user_fn):
                username = user_fn() or None
        except (psutil.AccessDenied, psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
            username = None
        cache[pid] = (name, exe_path, username)
        return name, exe_path, username, False
    except psutil.AccessDenied:
        entry = ("System / Protected", None, None)
        cache[pid] = entry
        return entry[0], entry[1], entry[2], True
    except (psutil.NoSuchProcess, psutil.ZombieProcess):
        entry = ("Unknown", None, None)
        cache[pid] = entry
        return entry[0], entry[1], entry[2], False


def _determine_direction(
    status: str,
    zone: str,
    local_port: int | None,
    remote_ip: str | None,
    remote_port: int | None,
) -> str:
    if status.upper() == "LISTEN" or not remote_ip:
        return "listening"
    if zone == "loopback":
        return "local"
    if local_port is not None and local_port < 1024 and (remote_port is None or remote_port >= 1024):
        return "inbound"
    return "outbound"


def _build_socket_detail(
    conn: Any,
    pid: int | None,
    proc_name: str,
    exe_path: str | None,
    username: str | None,
    resolve_dns: bool = False,
) -> SocketConnectionDetail:
    laddr = getattr(conn, "laddr", None)
    raddr = getattr(conn, "raddr", None)
    local_ip = str(getattr(laddr, "ip", "")) or None if laddr else None
    local_port = getattr(laddr, "port", None) if laddr else None
    remote_ip = str(getattr(raddr, "ip", "")) or None if raddr else None
    remote_port = getattr(raddr, "port", None) if raddr else None

    proto = _proto_label(int(getattr(conn, "type", 0)))
    status = str(getattr(conn, "status", "NONE") or "NONE").upper()
    is_listening = status == "LISTEN" or remote_ip is None

    zone = classify_connection_zone(remote_ip, is_listening=is_listening)
    direction = _determine_direction(status, zone, local_port, remote_ip, remote_port)
    service = identify_port_service(remote_port if remote_port else local_port, proto)

    remote_hostname: str | None = None
    if resolve_dns and remote_ip and zone not in ("loopback", "listening"):
        remote_hostname = resolve_hostname_cached(remote_ip)
        if remote_hostname is None:
            schedule_rdns_lookup(remote_ip)

    risk_level, risk_reasons = assess_connection_risk(
        exe_path=exe_path,
        process_name=proc_name,
        protocol=proto,
        status=status,
        local_ip=local_ip,
        local_port=local_port,
        remote_ip=remote_ip,
        remote_port=remote_port,
        zone=zone,
    )

    return SocketConnectionDetail(
        pid=pid,
        process_name=proc_name,
        exe_path=exe_path,
        username=username,
        protocol=proto,
        status=status,
        local_ip=local_ip,
        local_port=local_port,
        remote_ip=remote_ip,
        remote_port=remote_port,
        remote_hostname=remote_hostname,
        service=service,
        direction=direction,
        zone=zone,
        risk_level=risk_level,
        risk_reasons=risk_reasons,
    )


def _collect_detailed(
    include_local: bool = False,
    top: int = 20,
    resolve_dns: bool = False,
    sampler: BandwidthSampler | None = None,
) -> tuple[list[AppNetworkUsage], int, int, list[SocketConnectionDetail], int, int, int, int, int]:
    """Collect active connections with full metadata, grouping, and risk scoring."""
    access_denied_count = 0
    try:
        conns = psutil.net_connections(kind="inet")
    except psutil.AccessDenied:
        return [], 0, 1, [], 0, 0, 0, 0, 0

    meta_cache: dict[int | None, tuple[str, str | None, str | None]] = {}
    grouped: dict[tuple[int | None, str], dict[str, Any]] = defaultdict(
        lambda: {
            "exe_path": None,
            "username": None,
            "established": 0,
            "total": 0,
            "tcp_count": 0,
            "udp_count": 0,
            "listening_count": 0,
            "endpoints": [],
            "protocols": set(),
            "local_ports": set(),
            "remote_ports": set(),
            "services": set(),
            "external_ips": set(),
            "risk_level": "normal",
            "risk_reasons": set(),
            "connections": [],
        }
    )

    all_details: list[SocketConnectionDetail] = []
    all_external_ips: set[str] = set()
    tcp_total = 0
    udp_total = 0
    listening_total = 0
    total_active = 0

    for conn in conns:
        raddr = getattr(conn, "raddr", None)
        has_remote = bool(raddr and getattr(raddr, "ip", None))

        if not include_local:
            if not has_remote:
                continue
            if _is_loopback_or_unspecified(str(raddr.ip)):
                continue

        pid = getattr(conn, "pid", None)
        proc_name, exe_path, username, denied = _resolve_process_meta(pid, meta_cache)
        if denied:
            access_denied_count += 1

        detail = _build_socket_detail(
            conn=conn,
            pid=pid,
            proc_name=proc_name,
            exe_path=exe_path,
            username=username,
            resolve_dns=resolve_dns,
        )
        all_details.append(detail)
        total_active += 1

        if detail.protocol == "TCP":
            tcp_total += 1
        elif detail.protocol == "UDP":
            udp_total += 1
        if detail.direction == "listening":
            listening_total += 1
        if detail.remote_ip and detail.zone not in ("loopback", "listening"):
            all_external_ips.add(detail.remote_ip)

        entry = grouped[(pid, proc_name)]
        entry["exe_path"] = exe_path
        entry["username"] = username
        entry["total"] += 1
        entry["connections"].append(detail)
        entry["protocols"].add(detail.protocol)

        if detail.status == "ESTABLISHED":
            entry["established"] += 1
        if detail.protocol == "TCP":
            entry["tcp_count"] += 1
        elif detail.protocol == "UDP":
            entry["udp_count"] += 1
        if detail.direction == "listening":
            entry["listening_count"] += 1
        if detail.local_port is not None and detail.local_port > 0:
            entry["local_ports"].add(detail.local_port)
        if detail.remote_port is not None and detail.remote_port > 0:
            entry["remote_ports"].add(detail.remote_port)
        if detail.service:
            entry["services"].add(detail.service)
        if detail.remote_ip and detail.zone not in ("loopback", "listening"):
            entry["external_ips"].add(detail.remote_ip)

        entry["risk_level"] = _max_risk(entry["risk_level"], detail.risk_level)
        entry["risk_reasons"].update(detail.risk_reasons)

        if detail.remote_ip and detail.remote_port is not None:
            ep = f"{detail.remote_ip}:{detail.remote_port}"
            if ep not in entry["endpoints"] and len(entry["endpoints"]) < 8:
                entry["endpoints"].append(ep)

    apps: list[AppNetworkUsage] = []
    flagged_apps_count = 0

    for (pid, name), data in grouped.items():
        ext_count = len(data["external_ips"])
        risk_level = data["risk_level"]
        risk_reasons = set(data["risk_reasons"])
        if ext_count > 25:
            risk_reasons.add("high_fanout")
            risk_level = _max_risk(risk_level, "warn")

        if risk_level in ("warn", "high"):
            flagged_apps_count += 1

        io_read_bps: float | None = None
        io_write_bps: float | None = None
        if sampler is not None and pid is not None and pid > 0:
            io_read_bps, io_write_bps = sampler.sample_process_io(pid)

        apps.append(
            AppNetworkUsage(
                pid=pid,
                name=name,
                established_count=int(data["established"]),
                total_connections=int(data["total"]),
                remote_endpoints=list(data["endpoints"]),
                protocols=sorted(data["protocols"]),
                exe_path=data["exe_path"],
                username=data["username"],
                tcp_count=int(data["tcp_count"]),
                udp_count=int(data["udp_count"]),
                listening_count=int(data["listening_count"]),
                external_ip_count=ext_count,
                local_ports=sorted(data["local_ports"]),
                remote_ports=sorted(data["remote_ports"]),
                services=sorted(data["services"]),
                risk_level=risk_level,
                risk_reasons=sorted(risk_reasons),
                io_read_bps=io_read_bps,
                io_write_bps=io_write_bps,
                connections=list(data["connections"]),
            )
        )

    apps.sort(key=lambda a: (-a.established_count, -a.total_connections, a.name.lower()))
    if top > 0:
        apps = apps[:top]

    return (
        apps,
        total_active,
        access_denied_count,
        all_details,
        tcp_total,
        udp_total,
        listening_total,
        len(all_external_ips),
        flagged_apps_count,
    )


def collect_active_apps(
    include_local: bool = False,
    top: int = 20,
) -> tuple[list[AppNetworkUsage], int, int]:
    """Collect active internet/network connections grouped by process.

    Returns (apps, total_active_connections, access_denied_count).
    """
    apps, total_active, access_denied_count, *_ = _collect_detailed(
        include_local=include_local,
        top=top,
        resolve_dns=False,
        sampler=None,
    )
    return apps, total_active, access_denied_count


def inspect_process_detail(pid: int) -> dict[str, Any]:
    """Inspect detailed metadata and active sockets for a single process PID."""
    name: str | None = None
    exe_path: str | None = None
    cmdline: list[str] = []
    username: str | None = None
    cwd: str | None = None
    started_at_utc: str | None = None
    cpu_pct: float | None = None
    memory_mb: float | None = None
    parent_pid: int | None = None
    parent_name: str | None = None
    access_denied = False
    proc_conns: list[Any] = []

    try:
        proc = psutil.Process(pid)
        try:
            name = proc.name() or f"PID {pid}"
        except psutil.AccessDenied:
            access_denied = True
            name = "System / Protected"

        for attr_name, setter in (
            ("exe", lambda v: v or None),
            ("cmdline", lambda v: list(v) if v else []),
            ("username", lambda v: v or None),
            ("cwd", lambda v: v or None),
        ):
            try:
                fn = getattr(proc, attr_name, None)
                if callable(fn):
                    val = setter(fn())
                    if attr_name == "exe":
                        exe_path = val
                    elif attr_name == "cmdline":
                        cmdline = val
                    elif attr_name == "username":
                        username = val
                    elif attr_name == "cwd":
                        cwd = val
            except psutil.AccessDenied:
                access_denied = True
            except (psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
                pass

        try:
            ct = proc.create_time()
            if ct:
                started_at_utc = datetime.fromtimestamp(ct, tz=timezone.utc).isoformat()
        except psutil.AccessDenied:
            access_denied = True
        except (psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
            pass

        try:
            cpu_pct = round(float(proc.cpu_percent(interval=None)), 1)
        except psutil.AccessDenied:
            access_denied = True
        except (psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
            pass

        try:
            mem = proc.memory_info()
            if mem:
                memory_mb = round(float(mem.rss) / (1024.0 * 1024.0), 2)
        except psutil.AccessDenied:
            access_denied = True
        except (psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
            pass

        try:
            parent_pid = proc.ppid()
            if parent_pid:
                try:
                    parent_name = psutil.Process(parent_pid).name() or None
                except (psutil.AccessDenied, psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
                    parent_name = None
        except psutil.AccessDenied:
            access_denied = True
        except (psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
            pass

        try:
            net_conns_fn = getattr(proc, "net_connections", None) or getattr(proc, "connections", None)
            if callable(net_conns_fn):
                proc_conns = list(net_conns_fn(kind="inet"))
        except psutil.AccessDenied:
            access_denied = True
        except (psutil.NoSuchProcess, psutil.ZombieProcess, OSError):
            pass
    except psutil.AccessDenied:
        access_denied = True
        name = "System / Protected"
    except (psutil.NoSuchProcess, psutil.ZombieProcess):
        name = None

    if not proc_conns:
        try:
            proc_conns = [c for c in psutil.net_connections(kind="inet") if getattr(c, "pid", None) == pid]
        except (psutil.AccessDenied, OSError):
            pass

    proc_label = name or ("System / Protected" if access_denied else "Unknown")
    details: list[SocketConnectionDetail] = []
    tcp_count = 0
    udp_count = 0
    listening_count = 0
    external_ips: set[str] = set()
    risk_level = "normal"
    risk_reasons: set[str] = set()

    for conn in proc_conns:
        detail = _build_socket_detail(
            conn=conn,
            pid=pid,
            proc_name=proc_label,
            exe_path=exe_path,
            username=username,
            resolve_dns=True,
        )
        details.append(detail)
        if detail.protocol == "TCP":
            tcp_count += 1
        elif detail.protocol == "UDP":
            udp_count += 1
        if detail.direction == "listening":
            listening_count += 1
        if detail.remote_ip and detail.zone not in ("loopback", "listening"):
            external_ips.add(detail.remote_ip)
        risk_level = _max_risk(risk_level, detail.risk_level)
        risk_reasons.update(detail.risk_reasons)

    if len(external_ips) > 25:
        risk_reasons.add("high_fanout")
        risk_level = _max_risk(risk_level, "warn")

    return {
        "pid": pid,
        "name": name,
        "exe_path": exe_path,
        "cmdline": cmdline,
        "username": username,
        "cwd": cwd,
        "started_at_utc": started_at_utc,
        "cpu_pct": cpu_pct,
        "memory_mb": memory_mb,
        "parent_pid": parent_pid,
        "parent_name": parent_name,
        "access_denied": access_denied,
        "risk_level": risk_level,
        "risk_reasons": sorted(risk_reasons),
        "tcp_count": tcp_count,
        "udp_count": udp_count,
        "listening_count": listening_count,
        "connections": [serialize_socket_detail(d) for d in details],
    }


class BandwidthSampler:
    """Computes live system-wide throughput, per-process I/O deltas, and recent external events."""

    def __init__(self) -> None:
        self._last_time: float | None = None
        self._last_recv: int | None = None
        self._last_sent: int | None = None
        self._io_lock = threading.Lock()
        self._proc_io: dict[int, tuple[float, int, int]] = {}
        self._events_lock = threading.Lock()
        self.recent_events: deque[dict[str, Any]] = deque(maxlen=100)
        self._seen_external_keys: set[tuple[int | None, str, str, int | None]] = set()

    def sample_rates(self) -> tuple[float | None, float | None]:
        """Return (download_bps, upload_bps) since the previous call, or (None, None) on first call."""
        now = time.monotonic()
        counters = psutil.net_io_counters()
        if counters is None:
            return None, None

        if self._last_time is None or self._last_recv is None or self._last_sent is None:
            self._last_time = now
            self._last_recv = counters.bytes_recv
            self._last_sent = counters.bytes_sent
            return None, None

        elapsed = now - self._last_time
        if elapsed <= 0:
            return None, None

        dl_bps = max(0.0, (counters.bytes_recv - self._last_recv) / elapsed)
        ul_bps = max(0.0, (counters.bytes_sent - self._last_sent) / elapsed)

        self._last_time = now
        self._last_recv = counters.bytes_recv
        self._last_sent = counters.bytes_sent
        return dl_bps, ul_bps

    def sample_process_io(self, pid: int) -> tuple[float | None, float | None]:
        """Return per-process (read_bps, write_bps) using psutil.Process(pid).io_counters()."""
        if pid <= 0:
            return None, None
        try:
            proc = psutil.Process(pid)
            io_fn = getattr(proc, "io_counters", None)
            if not callable(io_fn):
                return None, None
            counters = io_fn()
            if counters is None:
                return None, None
            read_bytes = int(getattr(counters, "read_bytes", 0))
            write_bytes = int(getattr(counters, "write_bytes", 0))
        except (psutil.AccessDenied, psutil.NoSuchProcess, psutil.ZombieProcess, NotImplementedError, OSError):
            return None, None

        now = time.monotonic()
        with self._io_lock:
            prev = self._proc_io.get(pid)
            self._proc_io[pid] = (now, read_bytes, write_bytes)
            if len(self._proc_io) > 512:
                # Prune oldest entries to keep memory bounded
                oldest_pids = sorted(self._proc_io, key=lambda p: self._proc_io[p][0])[:128]
                for old_pid in oldest_pids:
                    if old_pid != pid:
                        self._proc_io.pop(old_pid, None)
            if prev is None:
                return None, None
            prev_t, prev_r, prev_w = prev
            elapsed = now - prev_t
            if elapsed <= 0:
                return None, None
            return max(0.0, (read_bytes - prev_r) / elapsed), max(0.0, (write_bytes - prev_w) / elapsed)

    def record_connections(
        self,
        connections: list[SocketConnectionDetail],
        timestamp_utc: str | None = None,
    ) -> None:
        """Record newly observed external connections into the recent_events ring buffer."""
        ts = timestamp_utc or datetime.now(timezone.utc).isoformat()
        with self._events_lock:
            if len(self._seen_external_keys) > 2000:
                self._seen_external_keys.clear()
            for conn in connections:
                if not conn.remote_ip or conn.zone in ("loopback", "listening") or conn.direction == "listening":
                    continue
                key = (conn.pid, conn.protocol, conn.remote_ip, conn.remote_port)
                if key in self._seen_external_keys:
                    continue
                self._seen_external_keys.add(key)
                self.recent_events.append(
                    {
                        "timestamp_utc": ts,
                        "pid": conn.pid,
                        "process_name": conn.process_name,
                        "exe_path": conn.exe_path,
                        "protocol": conn.protocol,
                        "local_port": conn.local_port,
                        "remote_ip": conn.remote_ip,
                        "remote_port": conn.remote_port,
                        "remote_hostname": conn.remote_hostname,
                        "service": conn.service,
                        "zone": conn.zone,
                        "risk_level": conn.risk_level,
                        "risk_reasons": list(conn.risk_reasons),
                    }
                )

    def get_recent_events(self, limit: int = 100) -> list[dict[str, Any]]:
        """Return up to *limit* most recently observed external connection events (newest first)."""
        if limit <= 0:
            return []
        with self._events_lock:
            return list(reversed(self.recent_events))[:limit]


def capture_snapshot(
    sampler: BandwidthSampler,
    include_local: bool = False,
    top: int = 20,
    resolve_dns: bool = False,
) -> NetworkActivitySnapshot:
    """Capture a complete network activity snapshot (throughput + active apps + socket details)."""
    ts = datetime.now(timezone.utc).isoformat()
    dl_bps, ul_bps = sampler.sample_rates()
    (
        apps,
        total_active,
        access_denied,
        all_connections,
        tcp_total,
        udp_total,
        listening_total,
        external_ips_total,
        flagged_apps_count,
    ) = _collect_detailed(
        include_local=include_local,
        top=top,
        resolve_dns=resolve_dns,
        sampler=sampler,
    )
    sampler.record_connections(all_connections, timestamp_utc=ts)
    return NetworkActivitySnapshot(
        timestamp_utc=ts,
        download_bps=dl_bps,
        upload_bps=ul_bps,
        apps=apps,
        total_active_connections=total_active,
        access_denied_count=access_denied,
        tcp_total=tcp_total,
        udp_total=udp_total,
        listening_total=listening_total,
        external_ips_total=external_ips_total,
        flagged_apps_count=flagged_apps_count,
        connections=all_connections,
    )


_VIRTUAL_IFACE_KEYWORDS = (
    "loopback",
    "vethernet",
    "vmware",
    "virtualbox",
    "vbox",
    "hyper-v",
    "tailscale",
    "zerotier",
    "wireguard",
    "npcap",
    "bluetooth",
    "isatap",
    "teredo",
    "docker",
    "wsl",
)
_WIFI_KEYWORDS = ("wi-fi", "wifi", "wlan", "wireless", "802.11")
_ETHERNET_KEYWORDS = ("ethernet", "eth", "lan", "gigabit", "realtek", "intel", "pcie", "en0")
_WIFI_SIGNAL_RE = re.compile(r"^\s*(?:Signal|Sinyal|Quality|Qualit[äe]t)\s*:\s*(\d{1,3})\s*%", re.IGNORECASE)
_WIFI_STATE_RE = re.compile(r"^\s*(?:State|Durum|Status)\s*:\s*(.+)$", re.IGNORECASE)


def _query_windows_wifi_signal() -> tuple[bool, int | None]:
    """Query Windows netsh wlan show interfaces for connection state and signal % (no SSID/BSSID/MAC)."""
    if platform.system().lower() != "windows":
        return False, None
    try:
        proc = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=2.0,
            shell=False,
        )
        if proc.returncode != 0 or not proc.stdout:
            return False, None
    except Exception:
        return False, None

    connected = False
    signal_pct: int | None = None
    for line in proc.stdout.splitlines():
        state_match = _WIFI_STATE_RE.match(line)
        if state_match:
            val = state_match.group(1).strip().lower()
            if val in ("connected", "bağlı", "bagli", "verbunden", "connecté"):
                connected = True
        sig_match = _WIFI_SIGNAL_RE.match(line)
        if sig_match:
            try:
                pct = int(sig_match.group(1))
                if 0 <= pct <= 100:
                    signal_pct = pct
            except ValueError:
                pass
    return connected, signal_pct


def get_interface_telemetry() -> dict[str, object]:
    """Return active network interface telemetry without storing SSID, BSSID, or MAC addresses."""
    try:
        stats = psutil.net_if_stats()
    except Exception:
        stats = {}

    wifi_connected, wifi_signal_pct = _query_windows_wifi_signal()

    candidates: list[tuple[int, str, object]] = []
    for name, st in stats.items():
        if not getattr(st, "isup", False):
            continue
        low = name.lower()
        if low == "lo" or "loopback" in low:
            continue
        is_virtual = any(kw in low for kw in _VIRTUAL_IFACE_KEYWORDS)
        speed = int(getattr(st, "speed", 0) or 0)
        # Rank: physical & non-virtual first, Wi-Fi first if connected, then higher link speed.
        score = 0
        if not is_virtual:
            score += 100
        if wifi_connected and any(kw in low for kw in _WIFI_KEYWORDS):
            score += 50
        elif not any(kw in low for kw in _WIFI_KEYWORDS) and speed > 0:
            score += 20
        if speed > 0:
            score += 10
        candidates.append((score, name, st))

    if not candidates:
        return {
            "interface_type": "Wi-Fi" if wifi_connected else "Other",
            "link_speed_mbps": None,
            "wifi_signal_pct": wifi_signal_pct if wifi_connected else None,
            "is_up": wifi_connected,
        }

    candidates.sort(key=lambda item: (item[0], getattr(item[2], "speed", 0)), reverse=True)
    _, primary_name, primary_stat = candidates[0]
    low_name = primary_name.lower()
    raw_speed = int(getattr(primary_stat, "speed", 0) or 0)
    link_speed_mbps: int | None = raw_speed if raw_speed > 0 else None

    if wifi_connected and any(kw in low_name for kw in _WIFI_KEYWORDS):
        iface_type = "Wi-Fi"
    elif any(kw in low_name for kw in _WIFI_KEYWORDS):
        iface_type = "Wi-Fi"
    elif any(kw in low_name for kw in _ETHERNET_KEYWORDS):
        iface_type = "Ethernet"
    else:
        iface_type = "Other"

    return {
        "interface_type": iface_type,
        "link_speed_mbps": link_speed_mbps,
        "wifi_signal_pct": wifi_signal_pct if (iface_type == "Wi-Fi" and wifi_connected) else None,
        "is_up": True,
    }


def compute_network_profile_id(gateway_ip: str | None) -> str:
    """Compute a privacy-safe 12-char network profile hash from interface_type and gateway IP."""
    telemetry = get_interface_telemetry()
    iface_type = str(telemetry.get("interface_type") or "Other")
    raw = f"{iface_type}|{gateway_ip or 'none'}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]
