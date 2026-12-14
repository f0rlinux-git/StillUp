"""Per-application active network connections and live throughput sampler."""

from __future__ import annotations

import hashlib
import ipaddress
import platform
import re
import socket
import subprocess
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone

import psutil


@dataclass(slots=True)
class AppNetworkUsage:
    """Aggregated active network connections for a single process."""

    pid: int | None
    name: str
    established_count: int
    total_connections: int
    remote_endpoints: list[str]
    protocols: list[str]


@dataclass(slots=True)
class NetworkActivitySnapshot:
    """Point-in-time snapshot of system throughput and active network apps."""

    timestamp_utc: str
    download_bps: float | None
    upload_bps: float | None
    apps: list[AppNetworkUsage]
    total_active_connections: int
    access_denied_count: int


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


def _resolve_process_name(
    pid: int | None,
    cache: dict[int | None, str],
) -> tuple[str, bool]:
    """Resolve process name by PID with caching and graceful permission fallback."""
    if pid in cache:
        return cache[pid], False
    if pid is None or pid == 0:
        cache[pid] = "System Idle / Kernel"
        return cache[pid], False
    try:
        name = psutil.Process(pid).name() or f"PID {pid}"
        cache[pid] = name
        return name, False
    except psutil.AccessDenied:
        cache[pid] = "System / Protected"
        return cache[pid], True
    except (psutil.NoSuchProcess, psutil.ZombieProcess):
        cache[pid] = "Unknown"
        return cache[pid], False


def collect_active_apps(
    include_local: bool = False,
    top: int = 20,
) -> tuple[list[AppNetworkUsage], int, int]:
    """Collect active internet/network connections grouped by process.

    Returns (apps, total_active_connections, access_denied_count).
    """
    access_denied_count = 0
    try:
        conns = psutil.net_connections(kind="inet")
    except psutil.AccessDenied:
        return [], 0, 1

    name_cache: dict[int | None, str] = {}
    grouped: dict[tuple[int | None, str], dict[str, object]] = defaultdict(
        lambda: {
            "established": 0,
            "total": 0,
            "endpoints": [],
            "protocols": set(),
        }
    )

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
        proc_name, denied = _resolve_process_name(pid, name_cache)
        if denied:
            access_denied_count += 1

        entry = grouped[(pid, proc_name)]
        entry["total"] = int(entry["total"]) + 1
        total_active += 1

        if str(getattr(conn, "status", "")).upper() == "ESTABLISHED":
            entry["established"] = int(entry["established"]) + 1

        protocols: set[str] = entry["protocols"]  # type: ignore[assignment]
        protocols.add(_proto_label(int(getattr(conn, "type", 0))))

        if has_remote:
            endpoints: list[str] = entry["endpoints"]  # type: ignore[assignment]
            ep = f"{raddr.ip}:{raddr.port}"
            if ep not in endpoints and len(endpoints) < 3:
                endpoints.append(ep)

    apps = [
        AppNetworkUsage(
            pid=pid,
            name=name,
            established_count=int(data["established"]),
            total_connections=int(data["total"]),
            remote_endpoints=list(data["endpoints"]),  # type: ignore[arg-type]
            protocols=sorted(data["protocols"]),  # type: ignore[arg-type]
        )
        for (pid, name), data in grouped.items()
    ]

    apps.sort(key=lambda a: (-a.established_count, -a.total_connections, a.name.lower()))
    if top > 0:
        apps = apps[:top]
    return apps, total_active, access_denied_count


class BandwidthSampler:
    """Computes live system-wide download and upload throughput using net_io_counters."""

    def __init__(self) -> None:
        self._last_time: float | None = None
        self._last_recv: int | None = None
        self._last_sent: int | None = None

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


def capture_snapshot(
    sampler: BandwidthSampler,
    include_local: bool = False,
    top: int = 20,
) -> NetworkActivitySnapshot:
    """Capture a complete network activity snapshot (throughput + active apps)."""
    dl_bps, ul_bps = sampler.sample_rates()
    apps, total_active, access_denied = collect_active_apps(include_local=include_local, top=top)
    return NetworkActivitySnapshot(
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
        download_bps=dl_bps,
        upload_bps=ul_bps,
        apps=apps,
        total_active_connections=total_active,
        access_denied_count=access_denied,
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
