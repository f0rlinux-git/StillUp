"""Live Ping and Traceroute diagnostics engine for StillUp.

Author: f0rlinux
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import csv
import ctypes
import http.client
import inspect
import io
import ipaddress
import json
import platform
import re
import socket
import ssl
import struct
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from collections import deque
from collections.abc import AsyncIterator, Iterator, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from icmplib import SocketPermissionError, async_ping

from stillup.collector import _tcp_connect_rtt_ms, calculate_jitter

_HOSTNAME_RE = re.compile(
    r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*$"
)
_HOP_LINE_RE = re.compile(r"^\s*(\d+)\s+(.*)$")
_RTT_TOKEN_RE = re.compile(r"(<\s*1|\d+(?:[.,]\d+)?)\s*ms\b", re.IGNORECASE)
_IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_IPV6_RE = re.compile(r"\b(?:[0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}\b")
_CGNAT_NETWORK = ipaddress.IPv4Network("100.64.0.0/10")

_RDNS_LOCK = threading.Lock()
_RDNS_CACHE: dict[str, str | None] = {}
_RDNS_PENDING: set[str] = set()
_RDNS_EXECUTOR = concurrent.futures.ThreadPoolExecutor(
    max_workers=8,
    thread_name_prefix="stillup-rdns",
)

_RDAP_LOCK = threading.Lock()
_RDAP_CACHE: dict[str, dict[str, Any]] = {}


@dataclass(slots=True)
class PingSample:
    """Single live ping packet probe result."""

    seq: int
    target: str
    reachable: bool
    rtt_ms: float | None
    method: str
    timestamp_utc: str


@dataclass(slots=True)
class PingSummary:
    """Aggregate statistics for a completed ping sequence."""

    target: str
    sent: int
    received: int
    loss_pct: float
    min_ms: float | None
    avg_ms: float | None
    max_ms: float | None
    jitter_ms: float | None
    method: str


@dataclass(slots=True)
class TracerouteHop:
    """Parsed single hop from tracert/traceroute output."""

    hop: int
    ip: str | None
    rtts_ms: list[float | None]
    avg_rtt_ms: float | None
    timed_out: bool
    raw_line: str


def validate_target(target: str) -> str:
    """Validate an IPv4/IPv6 address or RFC hostname, rejecting flags and shell metacharacters."""
    cleaned = target.strip()
    if not cleaned:
        raise ValueError("Target IP or hostname cannot be empty.")
    if len(cleaned) > 253:
        raise ValueError("Target hostname exceeds 253 characters.")
    if cleaned.startswith("-"):
        raise ValueError("Target cannot start with '-'.")
    if any(ch.isspace() for ch in cleaned):
        raise ValueError("Target cannot contain whitespace.")

    try:
        ipaddress.ip_address(cleaned)
        return cleaned
    except ValueError:
        pass

    if _HOSTNAME_RE.fullmatch(cleaned):
        return cleaned
    raise ValueError(f"Invalid IP address or hostname: '{cleaned}'")


async def stream_ping(
    target: str,
    count: int = 4,
    timeout_sec: float = 2.0,
    interval_sec: float = 0.5,
) -> AsyncIterator[PingSample]:
    """Yield live PingSample results packet-by-packet using ICMP with TCP 443 fallback."""
    clean_target = validate_target(target)
    clamped_count = max(1, min(50, int(count)))
    clamped_timeout = max(0.2, min(10.0, float(timeout_sec)))
    clamped_interval = max(0.05, min(5.0, float(interval_sec)))

    use_tcp = False
    for seq in range(1, clamped_count + 1):
        ts = datetime.now(timezone.utc).isoformat()
        rtt_ms: float | None = None
        reachable = False
        method = "tcp" if use_tcp else "icmp"

        if not use_tcp:
            try:
                host = await async_ping(
                    clean_target,
                    count=1,
                    timeout=clamped_timeout,
                    privileged=False,
                )
                if host.is_alive and host.rtts:
                    rtt_ms = round(float(host.rtts[0]), 2)
                    reachable = True
            except SocketPermissionError:
                use_tcp = True
                method = "tcp"
            except OSError:
                reachable = False

        if use_tcp:
            tcp_rtt = await _tcp_connect_rtt_ms(clean_target, 443, clamped_timeout)
            if tcp_rtt is not None:
                rtt_ms = round(tcp_rtt, 2)
                reachable = True

        yield PingSample(
            seq=seq,
            target=clean_target,
            reachable=reachable,
            rtt_ms=rtt_ms,
            method=method,
            timestamp_utc=ts,
        )

        if seq < clamped_count:
            await asyncio.sleep(clamped_interval)


def summarize_ping(target: str, samples: Sequence[PingSample]) -> PingSummary:
    """Compute aggregate packet loss, RTT stats, and jitter from PingSample results."""
    sent = len(samples)
    valid_rtts = [s.rtt_ms for s in samples if s.reachable and s.rtt_ms is not None]
    received = len(valid_rtts)
    loss_pct = round(((sent - received) / sent) * 100.0, 2) if sent > 0 else 100.0
    method = samples[-1].method if samples else "icmp"

    if valid_rtts:
        min_ms = round(min(valid_rtts), 2)
        avg_ms = round(sum(valid_rtts) / len(valid_rtts), 2)
        max_ms = round(max(valid_rtts), 2)
        jitter = calculate_jitter(valid_rtts)
        jitter_ms = round(jitter, 2) if jitter is not None else None
    else:
        min_ms = None
        avg_ms = None
        max_ms = None
        jitter_ms = None

    return PingSummary(
        target=target,
        sent=sent,
        received=received,
        loss_pct=loss_pct,
        min_ms=min_ms,
        avg_ms=avg_ms,
        max_ms=max_ms,
        jitter_ms=jitter_ms,
        method=method,
    )


def _extract_ip_address(text: str) -> str | None:
    """Extract the first valid IPv4 or IPv6 address from a traceroute hop line."""
    for match in _IPV4_RE.finditer(text):
        candidate = match.group(0)
        try:
            ipaddress.ip_address(candidate)
            return candidate
        except ValueError:
            continue
    for match in _IPV6_RE.finditer(text):
        candidate = match.group(0)
        try:
            ipaddress.ip_address(candidate)
            return candidate
        except ValueError:
            continue
    return None


def parse_traceroute_line(line: str) -> TracerouteHop | None:
    """Parse a single line of Windows tracert or POSIX traceroute output.

    Language-agnostic: handles English/Turkish Windows tracert and Linux/macOS traceroute.
    Returns None for header/banner/blank lines.
    """
    stripped = line.strip()
    if not stripped:
        return None
    match = _HOP_LINE_RE.match(stripped)
    if not match:
        return None

    hop_num = int(match.group(1))
    rest = match.group(2)

    rtts: list[float | None] = []
    for token_match in _RTT_TOKEN_RE.finditer(rest):
        raw_val = token_match.group(1).replace(" ", "").replace(",", ".")
        if raw_val == "<1":
            rtts.append(0.5)
        else:
            try:
                rtts.append(round(float(raw_val), 2))
            except ValueError:
                pass

    # Count explicit '*' timeout probes if fewer than 3 RTTs were found.
    star_count = len(re.findall(r"(?<!\S)\*(?!\S)", rest))
    for _ in range(star_count):
        if len(rtts) < 3:
            rtts.append(None)

    # Strip RTT tokens before searching for IPv4/IPv6 addresses.
    rest_no_rtts = _RTT_TOKEN_RE.sub(" ", rest)
    ip = _extract_ip_address(rest_no_rtts)

    valid_rtts = [r for r in rtts if r is not None]
    avg_rtt = round(sum(valid_rtts) / len(valid_rtts), 2) if valid_rtts else None
    timed_out = ip is None and len(valid_rtts) == 0

    return TracerouteHop(
        hop=hop_num,
        ip=ip,
        rtts_ms=rtts,
        avg_rtt_ms=avg_rtt,
        timed_out=timed_out,
        raw_line=stripped,
    )


def _resolve_target_ip(target: str) -> str | None:
    """Resolve a target IP or hostname to an IP string, preferring IPv4 with IPv6 fallback."""
    cleaned = target.strip()
    if not cleaned:
        return None
    try:
        return str(ipaddress.ip_address(cleaned))
    except ValueError:
        pass

    for family in (socket.AF_INET, socket.AF_INET6):
        try:
            infos = socket.getaddrinfo(cleaned, None, family=family, type=socket.SOCK_STREAM)
            if infos:
                return str(infos[0][4][0])
        except OSError:
            continue
    try:
        infos = socket.getaddrinfo(cleaned, None)
        if infos:
            return str(infos[0][4][0])
    except OSError:
        pass
    return None


def classify_hop_zone(ip: str | None, target_ip: str | None = None) -> str:
    """Classify a hop IP into timeout, target, cgnat, lan, or wan."""
    if not ip:
        return "timeout"
    try:
        addr = ipaddress.ip_address(ip.strip())
    except ValueError:
        return "wan"

    if target_ip:
        try:
            if addr == ipaddress.ip_address(target_ip.strip()):
                return "target"
        except ValueError:
            if ip.strip() == target_ip.strip():
                return "target"

    if isinstance(addr, ipaddress.IPv4Address) and addr in _CGNAT_NETWORK:
        return "cgnat"
    if addr.is_private or addr.is_loopback or addr.is_link_local:
        return "lan"
    return "wan"


def analyze_hop_losses(hops: list[dict[str, Any]]) -> None:
    """Annotate hop dicts in-place with loss_kind and is_root_cause."""
    root_cause_assigned = False
    for idx, hop in enumerate(hops):
        ip = hop.get("ip")
        loss_pct = float(hop.get("loss_pct", 0.0) or 0.0)
        hop["is_root_cause"] = False

        if not ip:
            hop["loss_kind"] = "no_reply"
            continue
        if loss_pct <= 0.0:
            hop["loss_kind"] = "none"
            continue

        downstream_losses = [
            float(d.get("loss_pct", 0.0) or 0.0)
            for d in hops[idx + 1 :]
            if d.get("ip")
        ]
        if downstream_losses:
            min_downstream_loss = min(downstream_losses)
            if min_downstream_loss < loss_pct * 0.5 and min_downstream_loss < 5.0:
                hop["loss_kind"] = "icmp_ratelimit"
                continue

        hop["loss_kind"] = "real_loss"
        if not root_cause_assigned:
            hop["is_root_cause"] = True
            root_cause_assigned = True


def _discover_hops_windows_icmp(
    resolved_ip: str,
    max_hops: int = 0,
    timeout_sec: float = 2.0,
    cancel_event: threading.Event | None = None,
    stop_after_timeouts: int = 5,
) -> list[TracerouteHop] | None:
    """Discover route hops on Windows using unprivileged IcmpSendEcho in 16-TTL parallel waves."""
    if platform.system().lower() != "windows":
        return None
    try:
        addr = ipaddress.ip_address(resolved_ip)
    except ValueError:
        return None
    if not isinstance(addr, ipaddress.IPv4Address):
        return None

    effective_max = 255 if int(max_hops) <= 0 else max(1, min(255, int(max_hops)))
    timeout_ms = max(200, min(10000, int(float(timeout_sec) * 1000)))
    stop_limit = max(0, int(stop_after_timeouts))

    try:
        from ctypes import wintypes

        class _IpOptionInformation(ctypes.Structure):
            _fields_ = [
                ("Ttl", ctypes.c_ubyte),
                ("Tos", ctypes.c_ubyte),
                ("Flags", ctypes.c_ubyte),
                ("OptionsSize", ctypes.c_ubyte),
                ("OptionsData", ctypes.c_void_p),
            ]

        class _IcmpEchoReply(ctypes.Structure):
            _fields_ = [
                ("Address", ctypes.c_uint32),
                ("Status", ctypes.c_uint32),
                ("RoundTripTime", ctypes.c_uint32),
                ("DataSize", ctypes.c_uint16),
                ("Reserved", ctypes.c_uint16),
                ("Data", ctypes.c_void_p),
                ("Options", _IpOptionInformation),
            ]

        iphlpapi = ctypes.windll.iphlpapi
        iphlpapi.IcmpCreateFile.argtypes = []
        iphlpapi.IcmpCreateFile.restype = ctypes.c_void_p
        iphlpapi.IcmpCloseHandle.argtypes = [ctypes.c_void_p]
        iphlpapi.IcmpCloseHandle.restype = wintypes.BOOL
        iphlpapi.IcmpSendEcho.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_void_p,
            wintypes.WORD,
            ctypes.POINTER(_IpOptionInformation),
            ctypes.c_void_p,
            wintypes.DWORD,
            wintypes.DWORD,
        ]
        iphlpapi.IcmpSendEcho.restype = wintypes.DWORD

        dest_ip_int = struct.unpack("<I", socket.inet_aton(resolved_ip))[0]
        payload = b"stillup-trace"
        reply_size = ctypes.sizeof(_IcmpEchoReply) + len(payload) + 64
        invalid_handle = ctypes.c_void_p(-1).value

        def _probe_ttl(ttl: int) -> tuple[int, str | None, float | None, int | None]:
            if cancel_event is not None and cancel_event.is_set():
                return ttl, None, None, None
            handle = iphlpapi.IcmpCreateFile()
            if not handle or handle == invalid_handle:
                raise OSError("IcmpCreateFile failed")
            try:
                opt = _IpOptionInformation(Ttl=ttl)
                buf = ctypes.create_string_buffer(reply_size)
                rc = iphlpapi.IcmpSendEcho(
                    handle,
                    dest_ip_int,
                    payload,
                    len(payload),
                    ctypes.byref(opt),
                    buf,
                    reply_size,
                    timeout_ms,
                )
                if rc == 0:
                    return ttl, None, None, None
                reply = _IcmpEchoReply.from_buffer_copy(buf)
                status = int(reply.Status)
                # IP_SUCCESS (0) or IP_TTL_EXPIRED_TRANSIT (11013)
                if status in (0, 11013) and reply.Address != 0:
                    hop_ip = socket.inet_ntoa(struct.pack("<I", reply.Address))
                    rtt = 0.5 if reply.RoundTripTime == 0 else round(float(reply.RoundTripTime), 2)
                    return ttl, hop_ip, rtt, status
                return ttl, None, None, status
            finally:
                iphlpapi.IcmpCloseHandle(handle)

        hops: list[TracerouteHop] = []
        consecutive_timeouts = 0
        reached = False

        with concurrent.futures.ThreadPoolExecutor(max_workers=16, thread_name_prefix="stillup-icmp") as pool:
            for wave_start in range(1, effective_max + 1, 16):
                if cancel_event is not None and cancel_event.is_set():
                    break
                wave_ttls = list(range(wave_start, min(effective_max, wave_start + 15) + 1))
                results = list(pool.map(_probe_ttl, wave_ttls))
                for ttl, hop_ip, rtt, status in results:
                    if cancel_event is not None and cancel_event.is_set():
                        reached = True
                        break
                    timed_out = hop_ip is None
                    raw_line = (
                        f"{ttl:>3}     *        *        *     Request timed out."
                        if timed_out
                        else f"{ttl:>3}    {rtt} ms  {hop_ip}"
                    )
                    hops.append(
                        TracerouteHop(
                            hop=ttl,
                            ip=hop_ip,
                            rtts_ms=[rtt] if rtt is not None else [None],
                            avg_rtt_ms=rtt,
                            timed_out=timed_out,
                            raw_line=raw_line,
                        )
                    )
                    if timed_out:
                        consecutive_timeouts += 1
                    else:
                        consecutive_timeouts = 0

                    if status == 0 or (hop_ip is not None and hop_ip == resolved_ip):
                        reached = True
                        break
                    if stop_limit > 0 and consecutive_timeouts >= stop_limit:
                        while hops and hops[-1].timed_out:
                            hops.pop()
                        reached = True
                        break
                if reached:
                    break

        if stop_limit > 0:
            while hops and hops[-1].timed_out:
                hops.pop()
        return hops
    except Exception:
        return None


def iter_traceroute(
    target: str,
    max_hops: int = 0,
    timeout_sec: float = 2.0,
    resolve_dns: bool = False,
    cancel_event: threading.Event | None = None,
    stop_after_timeouts: int = 5,
    use_fast_windows: bool = True,
) -> Iterator[TracerouteHop]:
    """Run fast Windows ICMP discovery or tracert/traceroute safely (shell=False) and yield TracerouteHop objects."""
    clean_target = validate_target(target)
    effective_max = 255 if int(max_hops) <= 0 else max(1, min(255, int(max_hops)))
    clamped_timeout = max(0.2, min(10.0, float(timeout_sec)))
    stop_limit = max(0, int(stop_after_timeouts))

    system = platform.system().lower()
    if use_fast_windows and system == "windows":
        resolved_ip = _resolve_target_ip(clean_target)
        if resolved_ip:
            fast_hops = _discover_hops_windows_icmp(
                resolved_ip=resolved_ip,
                max_hops=effective_max,
                timeout_sec=clamped_timeout,
                cancel_event=cancel_event,
                stop_after_timeouts=stop_limit,
            )
            if fast_hops is not None:
                for hop in fast_hops:
                    if cancel_event is not None and cancel_event.is_set():
                        return
                    yield hop
                return

    if system == "windows":
        cmd = [
            "tracert",
            *([] if resolve_dns else ["-d"]),
            "-h",
            str(effective_max),
            "-w",
            str(max(200, int(clamped_timeout * 1000))),
            clean_target,
        ]
    else:
        cmd = [
            "traceroute",
            *([] if resolve_dns else ["-n"]),
            "-m",
            str(effective_max),
            "-w",
            str(max(1, int(round(clamped_timeout)))),
            clean_target,
        ]

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=False,
    )

    pending_timeouts: list[TracerouteHop] = []
    try:
        assert proc.stdout is not None
        for raw_line in proc.stdout:
            if cancel_event is not None and cancel_event.is_set():
                break
            hop = parse_traceroute_line(raw_line)
            if hop is None:
                continue
            if stop_limit > 0:
                if hop.timed_out:
                    pending_timeouts.append(hop)
                    if len(pending_timeouts) >= stop_limit:
                        pending_timeouts.clear()
                        break
                else:
                    if pending_timeouts:
                        for p_hop in pending_timeouts:
                            yield p_hop
                        pending_timeouts.clear()
                    yield hop
            else:
                yield hop
    finally:
        if proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=1.5)
            except Exception:
                try:
                    proc.kill()
                    proc.wait(timeout=1.5)
                except Exception:
                    pass


async def _probe_once_async(target: str, timeout_sec: float, use_tcp: list[bool]) -> float | None:
    """Send a single ICMP echo probe with automatic TCP/443 fallback."""
    if not use_tcp[0]:
        try:
            host = await async_ping(target, count=1, timeout=timeout_sec, privileged=False)
            if host.is_alive and host.rtts:
                return round(float(host.rtts[0]), 2)
            return None
        except SocketPermissionError:
            use_tcp[0] = True
        except OSError:
            return None
    rtt = await _tcp_connect_rtt_ms(target, 443, timeout_sec)
    return round(rtt, 2) if rtt is not None else None


def _format_mtr_hops(hop_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    formatted: list[dict[str, Any]] = []
    for rec in hop_records:
        sent = int(rec["sent"])
        rtts: list[float] = rec["rtts"]
        received = len(rtts)
        loss_pct = round(((sent - received) / sent) * 100.0, 1) if sent > 0 else 100.0
        last_ms = rec["last_ms"]
        avg_ms = round(sum(rtts) / received, 2) if received > 0 else None
        best_ms = round(min(rtts), 2) if received > 0 else None
        worst_ms = round(max(rtts), 2) if received > 0 else None
        formatted.append(
            {
                "hop": rec["hop"],
                "ip": rec["ip"],
                "sent": sent,
                "received": received,
                "loss_pct": loss_pct,
                "last_ms": last_ms,
                "avg_ms": avg_ms,
                "best_ms": best_ms,
                "worst_ms": worst_ms,
            }
        )
    analyze_hop_losses(formatted)
    return formatted


def _call_iter_traceroute(
    target: str,
    max_hops: int,
    timeout_sec: float,
    resolve_dns: bool,
    cancel_event: threading.Event | None,
    stop_after_timeouts: int,
) -> Iterator[TracerouteHop]:
    params = inspect.signature(iter_traceroute).parameters
    kwargs: dict[str, Any] = {
        "max_hops": max_hops,
        "timeout_sec": timeout_sec,
        "resolve_dns": resolve_dns,
        "cancel_event": cancel_event,
    }
    if "stop_after_timeouts" in params:
        kwargs["stop_after_timeouts"] = stop_after_timeouts
    return iter_traceroute(target, **kwargs)


def iter_mtr(
    target: str,
    cycles: int = 5,
    max_hops: int = 0,
    timeout_sec: float = 1.5,
    cancel_event: threading.Event | None = None,
    stop_after_timeouts: int = 5,
) -> Iterator[dict[str, Any]]:
    """Run an MTR-style multi-cycle hop latency/loss probe and yield per-cycle stats."""
    clean_target = validate_target(target)
    clamped_cycles = 0 if int(cycles) <= 0 else max(1, min(100, int(cycles)))
    effective_max_hops = 0 if int(max_hops) <= 0 else max(1, min(255, int(max_hops)))
    clamped_timeout = max(0.2, min(10.0, float(timeout_sec)))
    stop_limit = max(0, int(stop_after_timeouts))

    hop_records: list[dict[str, Any]] = []
    for thop in _call_iter_traceroute(
        clean_target,
        max_hops=effective_max_hops,
        timeout_sec=clamped_timeout,
        resolve_dns=False,
        cancel_event=cancel_event,
        stop_after_timeouts=stop_limit,
    ):
        if cancel_event is not None and cancel_event.is_set():
            return
        rtts: list[float] = []
        last_ms: float | None = None
        if thop.avg_rtt_ms is not None and not thop.timed_out:
            val = round(float(thop.avg_rtt_ms), 2)
            rtts.append(val)
            last_ms = val
        hop_records.append(
            {
                "hop": thop.hop,
                "ip": thop.ip,
                "sent": 1,
                "rtts": rtts,
                "last_ms": last_ms,
            }
        )

    yield {
        "cycle": 1,
        "total_cycles": clamped_cycles,
        "hops": _format_mtr_hops(hop_records),
    }

    if clamped_cycles == 1 or not hop_records:
        return

    use_tcp = [False]

    async def _probe_cycle_hops() -> list[float | None]:
        coros = []
        for rec in hop_records:
            ip = rec["ip"]
            if ip:
                coros.append(_probe_once_async(ip, clamped_timeout, use_tcp))
            else:
                async def _none() -> None:
                    return None
                coros.append(_none())
        return list(await asyncio.gather(*coros))

    cycle_num = 2
    while clamped_cycles == 0 or cycle_num <= clamped_cycles:
        if cancel_event is not None and cancel_event.is_set():
            return
        cycle_rtts = asyncio.run(_probe_cycle_hops())
        for rec, rtt in zip(hop_records, cycle_rtts):
            rec["sent"] += 1
            rec["last_ms"] = rtt
            if rtt is not None:
                rec["rtts"].append(rtt)
        yield {
            "cycle": cycle_num,
            "total_cycles": clamped_cycles,
            "hops": _format_mtr_hops(hop_records),
        }
        cycle_num += 1


def _bufferbloat_grade(delta_ms: float | None) -> str:
    if delta_ms is None:
        return "N/A"
    if delta_ms < 5.0:
        return "A+"
    if delta_ms < 30.0:
        return "A"
    if delta_ms < 60.0:
        return "B"
    if delta_ms < 200.0:
        return "C"
    if delta_ms < 400.0:
        return "D"
    return "F"


_DOWNLOAD_ENDPOINTS: tuple[tuple[str, str, int, str], ...] = (
    ("CacheFly CDN", "cachefly.cachefly.net", 443, "/100mb.test"),
    ("OVH Proof", "proof.ovh.net", 443, "/files/100Mb.dat"),
    ("Hetzner FSN1", "fsn1-speed.hetzner.com", 443, "/100MB.bin"),
    ("Hetzner NBG1", "nbg1-speed.hetzner.com", 443, "/100MB.bin"),
    ("Hetzner HEL1", "hel1-speed.hetzner.com", 443, "/100MB.bin"),
    ("Cloudflare Speed", "speed.cloudflare.com", 443, "/__down?bytes=25000000"),
)
_UPLOAD_ENDPOINTS: tuple[tuple[str, str, int, str, int], ...] = (
    ("Cloudflare Speed", "speed.cloudflare.com", 443, "/__up", 8 * 1024 * 1024),
    ("HTTPBin EU", "eu.httpbin.org", 443, "/post", 1 * 1024 * 1024),
)
_ENDPOINT_COOLDOWN_LOCK = threading.Lock()
_ENDPOINT_COOLDOWNS: dict[str, float] = {}

_CLOUDFLARE_DOWN_URL = "https://speed.cloudflare.com/__down?bytes=25000000"
_CLOUDFLARE_UP_URL = "https://speed.cloudflare.com/__up"
_CLOUDFLARE_HOST = "speed.cloudflare.com"
_CLOUDFLARE_PORT = 443
_CLOUDFLARE_DOWN_PATH = "/__down?bytes=50000000"
_CLOUDFLARE_UP_PATH = "/__up"
_DL_CHUNK_BYTES = 262_144
_UL_CHUNK_BYTES = 65_536
_UL_PAYLOAD_BYTES = 8 * 1024 * 1024
_UPLOAD_CHUNK = b"\x00" * _UL_CHUNK_BYTES


def _parse_retry_after(resp: Any, default_sec: float = 300.0) -> float:
    """Parse HTTP Retry-After seconds header, clamped to 60..3600s."""
    headers = getattr(resp, "headers", None)
    raw = headers.get("Retry-After") if headers is not None else None
    if raw is None and hasattr(resp, "getheader"):
        raw = resp.getheader("Retry-After")
    if raw is not None:
        try:
            val = float(str(raw).strip())
            return max(60.0, min(3600.0, val))
        except (TypeError, ValueError):
            pass
    return default_sec


def _mark_endpoint_cooldown(host: str, cooldown_sec: float) -> None:
    """Place an endpoint host on thread-safe monotonic cooldown."""
    until = time.monotonic() + max(1.0, float(cooldown_sec))
    with _ENDPOINT_COOLDOWN_LOCK:
        prev = _ENDPOINT_COOLDOWNS.get(host, 0.0)
        if until > prev:
            _ENDPOINT_COOLDOWNS[host] = until


def _is_endpoint_cooled_down(host: str) -> bool:
    """Return True if host is currently in cooldown."""
    now = time.monotonic()
    with _ENDPOINT_COOLDOWN_LOCK:
        until = _ENDPOINT_COOLDOWNS.get(host)
        if until is None:
            return False
        if now >= until:
            _ENDPOINT_COOLDOWNS.pop(host, None)
            return False
        return True


def _next_healthy_endpoint_index(pool: Sequence[tuple[Any, ...]], start_idx: int = 0) -> int | None:
    """Return index of first non-cooled-down endpoint at or after start_idx, or None."""
    n = len(pool)
    if n == 0:
        return None
    for offset in range(n):
        idx = (start_idx + offset) % n
        if not _is_endpoint_cooled_down(pool[idx][1]):
            return idx
    return None


def _compute_capabilities(
    grade: str,
    loaded_rtt_ms: float | None,
    download_mbps: float | None,
    upload_mbps: float | None,
) -> dict[str, str]:
    """Compute Waveform-aligned connection capability ratings."""
    dl = download_mbps or 0.0
    ul = upload_mbps or 0.0

    if grade in ("A+", "A") and loaded_rtt_ms is not None and loaded_rtt_ms <= 60.0:
        gaming = "good"
    elif grade in ("A+", "A", "B", "C") and loaded_rtt_ms is not None and loaded_rtt_ms <= 120.0:
        gaming = "warn"
    else:
        gaming = "poor"

    if grade in ("A+", "A", "B") and ul >= 3.0 and dl >= 5.0:
        video_calls = "good"
    elif grade in ("A+", "A", "B", "C") and ul >= 1.0 and dl >= 2.0:
        video_calls = "warn"
    else:
        video_calls = "poor"

    if dl >= 25.0 and grade not in ("F", "N/A"):
        video_streaming = "good"
    elif dl >= 5.0 and grade != "N/A":
        video_streaming = "warn"
    else:
        video_streaming = "poor"

    if dl >= 5.0 and grade not in ("F", "N/A"):
        web_browsing = "good"
    elif dl >= 1.0 and grade != "N/A":
        web_browsing = "warn"
    else:
        web_browsing = "poor"

    return {
        "web_browsing": web_browsing,
        "video_calls": video_calls,
        "video_streaming": video_streaming,
        "low_latency_gaming": gaming,
    }


def _open_https_connection(
    host: str,
    port: int,
    timeout: float,
    ssl_context: ssl.SSLContext,
    rcvbuf: int | None = None,
    sndbuf: int | None = None,
) -> http.client.HTTPSConnection:
    """Open a tuned HTTPSConnection for persistent high-throughput transfers."""
    conn = http.client.HTTPSConnection(host, port, timeout=timeout, context=ssl_context)
    conn.connect()
    sock = getattr(conn, "sock", None)
    if sock is not None:
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            if rcvbuf is not None:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, rcvbuf)
            if sndbuf is not None:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, sndbuf)
            sock.settimeout(timeout)
        except OSError:
            pass
    return conn


class _ConnectionRegistry:
    """Thread-safe registry of active connections for instant phase shutdown."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._conns: set[Any] = set()
        self._closed = False

    def register(self, conn: Any) -> bool:
        with self._lock:
            if self._closed:
                return False
            self._conns.add(conn)
            return True

    def unregister(self, conn: Any) -> None:
        with self._lock:
            self._conns.discard(conn)

    def close_all(self) -> None:
        with self._lock:
            self._closed = True
            conns = list(self._conns)
            self._conns.clear()
        for conn in conns:
            _force_close_conn(conn)


def _force_close_conn(conn: Any) -> None:
    """Forcibly shut down and close an HTTP(S) connection to unblock I/O."""
    if conn is None:
        return
    sock = getattr(conn, "sock", None)
    if sock is not None:
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except Exception:
            pass
        try:
            sock.close()
        except Exception:
            pass
    try:
        conn.close()
    except Exception:
        pass


def _join_threads_until(threads: Sequence[threading.Thread], budget_sec: float = 0.5) -> None:
    """Join worker threads against a single shared deadline."""
    deadline = time.perf_counter() + budget_sec
    for th in threads:
        remaining = deadline - time.perf_counter()
        if remaining <= 0:
            break
        th.join(timeout=remaining)


def _compute_percentile(values: Sequence[float], pct: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    idx = (len(s) - 1) * (pct / 100.0)
    lo = int(idx)
    hi = min(lo + 1, len(s) - 1)
    frac = idx - lo
    return round(s[lo] * (1.0 - frac) + s[hi] * frac, 2)


def run_bufferbloat_test(
    target: str = "1.1.1.1",
    cancel_event: threading.Event | None = None,
    duration_sec: float = 10.0,
    idle_sec: float = 5.0,
    dl_streams: int = 8,
    ul_streams: int = 6,
) -> Iterator[dict[str, Any]]:
    """Measure idle vs full-saturation Download + Upload latency (bufferbloat)."""
    clean_target = validate_target(target)
    clamped_dur = max(0.3, min(30.0, float(duration_sec)))
    clamped_idle = max(0.2, min(10.0, float(idle_sec)))
    probe_step = 0.25 if clamped_dur >= 1.0 else 0.08
    idle_step = 0.25 if clamped_idle >= 1.0 else 0.08
    total_all_sec = clamped_idle + (2.0 * clamped_dur)
    use_tcp = [False]
    ssl_ctx = ssl.create_default_context()

    def _cancelled() -> bool:
        return cancel_event is not None and cancel_event.is_set()

    def _sleep_interruptible(seconds: float) -> None:
        if seconds <= 0:
            return
        if cancel_event is not None:
            cancel_event.wait(seconds)
            return
        time.sleep(seconds)

    def _run_probe_loop(
        phase_name: str,
        phase_dur: float,
        base_offset: float,
        worker_bytes: list[int] | None = None,
        step_sec: float = 0.25,
    ) -> Iterator[dict[str, Any]]:
        rtts: list[float] = []
        steady_rtts: list[float] = []
        mbps_samples: list[float] = []
        steady_mbps_samples: list[float] = []
        phase_start = time.perf_counter()
        warmup_sec = min(1.5, phase_dur * 0.2) if phase_dur >= 4.0 else 0.0
        steady_start_t: float | None = None
        steady_start_bytes = 0
        window: deque[tuple[float, int]] = deque()
        if worker_bytes is not None:
            window.append((phase_start, 0))

        probe_lock = threading.Lock()
        pending_rtts: deque[tuple[float, float | None]] = deque()
        probe_stop = threading.Event()
        probe_timeout = min(1.0, max(0.3, phase_dur))

        def _probe_worker() -> None:
            loop = asyncio.new_event_loop()
            try:
                while not probe_stop.is_set() and not _cancelled():
                    t_req = time.perf_counter()
                    try:
                        rtt_val = loop.run_until_complete(
                            _probe_once_async(clean_target, probe_timeout, use_tcp)
                        )
                    except Exception:
                        rtt_val = None
                    t_done = time.perf_counter() - phase_start
                    with probe_lock:
                        pending_rtts.append((t_done, rtt_val))
                    if probe_stop.is_set() or _cancelled():
                        break
                    spent = time.perf_counter() - t_req
                    wait_for = max(0.02, step_sec - spent)
                    probe_stop.wait(wait_for)
            finally:
                loop.close()

        probe_thread = threading.Thread(
            target=_probe_worker,
            name=f"stillup-bb-probe-{phase_name}",
            daemon=True,
        )
        probe_thread.start()

        try:
            next_tick = phase_start + step_sec
            while True:
                if _cancelled():
                    break

                now = time.perf_counter()
                wait_rem = next_tick - now
                while wait_rem > 0 and not _cancelled():
                    _sleep_interruptible(min(0.05, wait_rem))
                    now = time.perf_counter()
                    wait_rem = next_tick - now

                if _cancelled():
                    break

                now = time.perf_counter()
                elapsed2 = min(phase_dur, now - phase_start)

                latest_rtt: float | None = None
                with probe_lock:
                    while pending_rtts:
                        rtt_t, rtt_v = pending_rtts.popleft()
                        if rtt_v is not None:
                            rtts.append(rtt_v)
                            if rtt_t >= warmup_sec:
                                steady_rtts.append(rtt_v)
                            latest_rtt = rtt_v

                inst_mbps = 0.0
                if worker_bytes is not None:
                    cur_bytes = sum(worker_bytes)
                    if warmup_sec > 0 and steady_start_t is None and elapsed2 >= warmup_sec:
                        steady_start_t = now
                        steady_start_bytes = cur_bytes

                    window.append((now, cur_bytes))
                    cutoff = now - 0.75
                    while len(window) > 2 and window[1][0] <= cutoff:
                        window.popleft()

                    base_t, base_b = window[0]
                    dt = max(0.05, now - base_t)
                    delta_b = max(0, cur_bytes - base_b)
                    inst_mbps = round((delta_b * 8.0) / (dt * 1_000_000.0), 2)
                    mbps_samples.append(inst_mbps)
                    if elapsed2 >= warmup_sec:
                        steady_mbps_samples.append(inst_mbps)

                overall_progress = min(
                    99, max(1, int(((base_offset + elapsed2) / total_all_sec) * 100))
                )
                yield {
                    "event": "sample",
                    "phase": phase_name,
                    "elapsed_sec": round(elapsed2, 2),
                    "total_sec": round(phase_dur, 2),
                    "progress_pct": overall_progress,
                    "rtt_ms": round(latest_rtt, 2) if latest_rtt is not None else None,
                    "dl_mbps": inst_mbps if phase_name == "download" else 0.0,
                    "ul_mbps": inst_mbps if phase_name == "upload" else 0.0,
                }

                if elapsed2 >= phase_dur:
                    break
                next_tick = min(phase_start + phase_dur, next_tick + step_sec)
        finally:
            probe_stop.set()
            probe_thread.join(timeout=0.5)
            with probe_lock:
                while pending_rtts:
                    rtt_t, rtt_v = pending_rtts.popleft()
                    if rtt_v is not None:
                        rtts.append(rtt_v)
                        if rtt_t >= warmup_sec:
                            steady_rtts.append(rtt_v)

        end_now = time.perf_counter()
        total_elapsed = max(0.01, end_now - phase_start)
        total_bytes = sum(worker_bytes) if worker_bytes is not None else 0
        if steady_start_t is not None and end_now > steady_start_t:
            steady_elapsed = max(0.01, end_now - steady_start_t)
            steady_bytes = max(0, total_bytes - steady_start_bytes)
        else:
            steady_elapsed = total_elapsed
            steady_bytes = total_bytes

        yield {
            "event": "_phase_result",
            "rtts": rtts,
            "steady_rtts": steady_rtts,
            "mbps_samples": mbps_samples,
            "steady_mbps_samples": steady_mbps_samples,
            "elapsed": total_elapsed,
            "total_bytes": total_bytes,
            "steady_bytes": steady_bytes,
            "steady_elapsed": steady_elapsed,
        }

    # --- Phase 1: Idle ---
    yield {"event": "phase", "phase": "idle", "progress": 2, "target": clean_target, "duration_sec": clamped_dur}
    idle_rtts: list[float] = []
    for item in _run_probe_loop("idle", clamped_idle, 0.0, step_sec=idle_step):
        if item["event"] == "_phase_result":
            idle_rtts = item["rtts"]
        else:
            yield item

    if _cancelled():
        return

    idle_rtt_ms = round(sum(idle_rtts) / len(idle_rtts), 2) if idle_rtts else None
    idle_median_ms = _compute_percentile(idle_rtts, 50.0)
    idle_p95_ms = _compute_percentile(idle_rtts, 95.0)
    idle_min_ms = round(min(idle_rtts), 2) if idle_rtts else None
    idle_max_ms = round(max(idle_rtts), 2) if idle_rtts else None
    idle_jitter_ms = round(calculate_jitter(idle_rtts) or 0.0, 2) if len(idle_rtts) >= 2 else None

    first_dl_idx = _next_healthy_endpoint_index(_DOWNLOAD_ENDPOINTS, 0)
    initial_dl_ep = _DOWNLOAD_ENDPOINTS[first_dl_idx] if first_dl_idx is not None else _DOWNLOAD_ENDPOINTS[0]

    # Best-effort DNS warm-up before download phase
    try:
        socket.getaddrinfo(initial_dl_ep[1], initial_dl_ep[2], type=socket.SOCK_STREAM)
    except OSError:
        pass

    # --- Phase 2: Download Saturation ---
    yield {
        "event": "phase",
        "phase": "download",
        "progress": int((clamped_idle / total_all_sec) * 100),
        "target": clean_target,
        "server": initial_dl_ep[0],
        "idle_rtt_ms": idle_rtt_ms,
        "idle_median_ms": idle_median_ms,
        "idle_jitter_ms": idle_jitter_ms,
        "duration_sec": clamped_dur,
    }

    n_dl = max(1, int(dl_streams))
    dl_worker_bytes = [0] * n_dl
    dl_worker_server_bytes: list[dict[str, int]] = [{} for _ in range(n_dl)]
    dl_stop = threading.Event()
    dl_registry = _ConnectionRegistry()
    io_timeout = min(3.5, max(1.5, clamped_dur))

    def _dl_worker(idx: int) -> None:
        buf = bytearray(_DL_CHUNK_BYTES)
        conn: http.client.HTTPSConnection | None = None
        consecutive_errors = 0
        ep_cursor = first_dl_idx if first_dl_idx is not None else 0
        current_ep: tuple[str, str, int, str] | None = None

        try:
            while not dl_stop.is_set() and not _cancelled():
                healthy_idx = _next_healthy_endpoint_index(_DOWNLOAD_ENDPOINTS, ep_cursor)
                if healthy_idx is None:
                    break
                if current_ep is None or healthy_idx != ep_cursor:
                    if conn is not None:
                        dl_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                    ep_cursor = healthy_idx
                label, host, port, path = _DOWNLOAD_ENDPOINTS[ep_cursor]
                current_ep = (label, host, port, path)

                try:
                    if conn is None:
                        conn = _open_https_connection(
                            host,
                            port,
                            timeout=io_timeout,
                            ssl_context=ssl_ctx,
                            rcvbuf=1024 * 1024,
                        )
                        if not dl_registry.register(conn):
                            _force_close_conn(conn)
                            conn = None
                            break

                    conn.request(
                        "GET",
                        path,
                        headers={
                            "Host": host,
                            "User-Agent": "StillUp/0.1",
                            "Accept-Encoding": "identity",
                            "Connection": "keep-alive",
                        },
                    )
                    resp = conn.getresponse()
                    if resp.status == 429:
                        _mark_endpoint_cooldown(host, _parse_retry_after(resp, default_sec=300.0))
                        dl_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                        current_ep = None
                        ep_cursor = (ep_cursor + 1) % len(_DOWNLOAD_ENDPOINTS)
                        continue
                    if resp.status in (403, 503):
                        _mark_endpoint_cooldown(host, 120.0)
                        dl_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                        current_ep = None
                        ep_cursor = (ep_cursor + 1) % len(_DOWNLOAD_ENDPOINTS)
                        continue
                    if not (200 <= resp.status < 300):
                        raise http.client.HTTPException(f"HTTP {resp.status}")

                    while not dl_stop.is_set() and not _cancelled():
                        if hasattr(resp, "readinto"):
                            n = resp.readinto(buf)
                        else:
                            chunk = resp.read(_DL_CHUNK_BYTES)
                            n = len(chunk) if chunk else 0
                        if not n:
                            break
                        dl_worker_bytes[idx] += n
                        dl_worker_server_bytes[idx][label] = dl_worker_server_bytes[idx].get(label, 0) + n
                        consecutive_errors = 0

                    if getattr(resp, "will_close", True):
                        dl_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                except (OSError, TimeoutError, http.client.HTTPException, ssl.SSLError, Exception):
                    if conn is not None:
                        dl_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                    current_ep = None
                    if dl_stop.is_set() or _cancelled():
                        break
                    consecutive_errors += 1
                    ep_cursor = (ep_cursor + 1) % len(_DOWNLOAD_ENDPOINTS)
                    if consecutive_errors >= max(5, len(_DOWNLOAD_ENDPOINTS) * 2):
                        break
                    dl_stop.wait(min(0.25, 0.05 * consecutive_errors))
        finally:
            if conn is not None:
                dl_registry.unregister(conn)
                _force_close_conn(conn)

    dl_threads = [
        threading.Thread(target=_dl_worker, args=(i,), name=f"stillup-bb-dl-{i}", daemon=True)
        for i in range(n_dl)
    ]

    dl_rtts: list[float] = []
    dl_steady_rtts: list[float] = []
    dl_mbps_samples: list[float] = []
    dl_steady_mbps_samples: list[float] = []
    dl_elapsed = clamped_dur
    dl_total_bytes = 0
    dl_steady_bytes = 0
    dl_steady_elapsed = clamped_dur
    try:
        for th in dl_threads:
            th.start()

        for item in _run_probe_loop(
            "download", clamped_dur, clamped_idle, dl_worker_bytes, step_sec=probe_step
        ):
            if item["event"] == "_phase_result":
                dl_rtts = item["rtts"]
                dl_steady_rtts = item["steady_rtts"]
                dl_mbps_samples = item["mbps_samples"]
                dl_steady_mbps_samples = item["steady_mbps_samples"]
                dl_elapsed = item["elapsed"]
                dl_total_bytes = item["total_bytes"]
                dl_steady_bytes = item["steady_bytes"]
                dl_steady_elapsed = item["steady_elapsed"]
            else:
                yield item
    finally:
        dl_stop.set()
        dl_registry.close_all()
        _join_threads_until(dl_threads, budget_sec=0.5)

    if _cancelled():
        return

    dl_total_bytes = max(dl_total_bytes, sum(dl_worker_bytes))
    dl_server_totals: dict[str, int] = {}
    for per_worker in dl_worker_server_bytes:
        for srv_label, srv_bytes in per_worker.items():
            dl_server_totals[srv_label] = dl_server_totals.get(srv_label, 0) + srv_bytes
    dl_server: str | None = max(dl_server_totals, key=lambda k: dl_server_totals[k]) if dl_server_totals else None

    download_mbps: float | None = None
    dl_peak_mbps: float | None = None
    dl_loaded_rtt_ms: float | None = None
    dl_median_ms: float | None = None
    dl_p95_ms: float | None = None
    dl_min_ms: float | None = None
    dl_max_ms: float | None = None
    dl_delta_ms: float | None = None
    dl_grade = "N/A"
    if dl_total_bytes > 0:
        if clamped_dur >= 4.0 and dl_steady_bytes > 0:
            download_mbps = round((dl_steady_bytes * 8.0) / (dl_steady_elapsed * 1_000_000.0), 2)
        else:
            download_mbps = round((dl_total_bytes * 8.0) / (dl_elapsed * 1_000_000.0), 2)
        peak_pool = dl_steady_mbps_samples if dl_steady_mbps_samples else dl_mbps_samples
        dl_peak_mbps = round(max(peak_pool), 2) if peak_pool else download_mbps
        rtt_pool = dl_steady_rtts if dl_steady_rtts else dl_rtts
        if rtt_pool:
            dl_loaded_rtt_ms = round(sum(rtt_pool) / len(rtt_pool), 2)
            dl_median_ms = _compute_percentile(rtt_pool, 50.0)
            dl_p95_ms = _compute_percentile(rtt_pool, 95.0)
            dl_min_ms = round(min(rtt_pool), 2)
            dl_max_ms = round(max(rtt_pool), 2)
        if dl_loaded_rtt_ms is not None and idle_rtt_ms is not None:
            dl_delta_ms = round(max(0.0, dl_loaded_rtt_ms - idle_rtt_ms), 2)
            dl_grade = _bufferbloat_grade(dl_delta_ms)

    # Interruptible drain so router download queue clears before upload begins
    if clamped_dur >= 2.0 and not _cancelled():
        _sleep_interruptible(1.0)
        if _cancelled():
            return

    first_ul_idx = _next_healthy_endpoint_index(_UPLOAD_ENDPOINTS, 0)
    initial_ul_ep = _UPLOAD_ENDPOINTS[first_ul_idx] if first_ul_idx is not None else _UPLOAD_ENDPOINTS[0]

    # --- Phase 3: Upload Saturation ---
    yield {
        "event": "phase",
        "phase": "upload",
        "progress": int(((clamped_idle + clamped_dur) / total_all_sec) * 100),
        "target": clean_target,
        "server": initial_ul_ep[0],
        "dl_server": dl_server,
        "download_mbps": download_mbps,
        "dl_loaded_rtt_ms": dl_loaded_rtt_ms,
        "dl_delta_ms": dl_delta_ms,
        "dl_grade": dl_grade,
        "duration_sec": clamped_dur,
    }

    n_ul = max(1, int(ul_streams))
    ul_worker_bytes = [0] * n_ul
    ul_worker_server_bytes: list[dict[str, int]] = [{} for _ in range(n_ul)]
    ul_stop = threading.Event()
    ul_registry = _ConnectionRegistry()
    ul_view = memoryview(_UPLOAD_CHUNK)

    def _ul_worker(idx: int) -> None:
        conn: http.client.HTTPSConnection | None = None
        consecutive_errors = 0
        ep_cursor = first_ul_idx if first_ul_idx is not None else 0
        current_ep: tuple[str, str, int, str, int] | None = None

        try:
            while not ul_stop.is_set() and not _cancelled():
                healthy_idx = _next_healthy_endpoint_index(_UPLOAD_ENDPOINTS, ep_cursor)
                if healthy_idx is None:
                    break
                if current_ep is None or healthy_idx != ep_cursor:
                    if conn is not None:
                        ul_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                    ep_cursor = healthy_idx
                label, host, port, path, ul_payload_size = _UPLOAD_ENDPOINTS[ep_cursor]
                current_ep = (label, host, port, path, ul_payload_size)

                try:
                    if conn is None:
                        conn = _open_https_connection(
                            host,
                            port,
                            timeout=io_timeout,
                            ssl_context=ssl_ctx,
                        )
                        if not ul_registry.register(conn):
                            _force_close_conn(conn)
                            conn = None
                            break

                    conn.putrequest("POST", path, skip_host=True)
                    conn.putheader("Host", host)
                    conn.putheader("User-Agent", "StillUp/0.1")
                    conn.putheader("Content-Type", "application/octet-stream")
                    conn.putheader("Content-Length", str(ul_payload_size))
                    conn.putheader("Connection", "keep-alive")
                    conn.endheaders()

                    sent = 0
                    aborted = False
                    while sent < ul_payload_size:
                        if ul_stop.is_set() or _cancelled():
                            aborted = True
                            break
                        chunk_len = min(_UL_CHUNK_BYTES, ul_payload_size - sent)
                        conn.send(ul_view[:chunk_len])
                        sent += chunk_len
                        ul_worker_bytes[idx] += chunk_len
                        ul_worker_server_bytes[idx][label] = ul_worker_server_bytes[idx].get(label, 0) + chunk_len
                        consecutive_errors = 0

                    if aborted:
                        ul_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                        break

                    resp = conn.getresponse()
                    resp.read(1024)
                    if resp.status == 429:
                        ul_worker_bytes[idx] = max(0, ul_worker_bytes[idx] - sent)
                        ul_worker_server_bytes[idx][label] = max(
                            0, ul_worker_server_bytes[idx].get(label, 0) - sent
                        )
                        _mark_endpoint_cooldown(host, _parse_retry_after(resp, default_sec=300.0))
                        ul_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                        current_ep = None
                        ep_cursor = (ep_cursor + 1) % len(_UPLOAD_ENDPOINTS)
                        continue
                    if resp.status in (403, 503):
                        ul_worker_bytes[idx] = max(0, ul_worker_bytes[idx] - sent)
                        ul_worker_server_bytes[idx][label] = max(
                            0, ul_worker_server_bytes[idx].get(label, 0) - sent
                        )
                        _mark_endpoint_cooldown(host, 120.0)
                        ul_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                        current_ep = None
                        ep_cursor = (ep_cursor + 1) % len(_UPLOAD_ENDPOINTS)
                        continue
                    if not (200 <= resp.status < 300):
                        raise http.client.HTTPException(f"HTTP {resp.status}")
                    if getattr(resp, "will_close", True):
                        ul_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                except (OSError, TimeoutError, http.client.HTTPException, ssl.SSLError, Exception):
                    if conn is not None:
                        ul_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                    current_ep = None
                    if ul_stop.is_set() or _cancelled():
                        break
                    consecutive_errors += 1
                    ep_cursor = (ep_cursor + 1) % len(_UPLOAD_ENDPOINTS)
                    if consecutive_errors >= max(5, len(_UPLOAD_ENDPOINTS) * 2):
                        break
                    ul_stop.wait(min(0.25, 0.05 * consecutive_errors))
        finally:
            if conn is not None:
                ul_registry.unregister(conn)
                _force_close_conn(conn)

    ul_threads = [
        threading.Thread(target=_ul_worker, args=(i,), name=f"stillup-bb-ul-{i}", daemon=True)
        for i in range(n_ul)
    ]

    ul_rtts: list[float] = []
    ul_steady_rtts: list[float] = []
    ul_mbps_samples: list[float] = []
    ul_steady_mbps_samples: list[float] = []
    ul_elapsed = clamped_dur
    ul_total_bytes = 0
    ul_steady_bytes = 0
    ul_steady_elapsed = clamped_dur
    try:
        for th in ul_threads:
            th.start()

        for item in _run_probe_loop(
            "upload", clamped_dur, clamped_idle + clamped_dur, ul_worker_bytes, step_sec=probe_step
        ):
            if item["event"] == "_phase_result":
                ul_rtts = item["rtts"]
                ul_steady_rtts = item["steady_rtts"]
                ul_mbps_samples = item["mbps_samples"]
                ul_steady_mbps_samples = item["steady_mbps_samples"]
                ul_elapsed = item["elapsed"]
                ul_total_bytes = item["total_bytes"]
                ul_steady_bytes = item["steady_bytes"]
                ul_steady_elapsed = item["steady_elapsed"]
            else:
                yield item
    finally:
        ul_stop.set()
        ul_registry.close_all()
        _join_threads_until(ul_threads, budget_sec=0.5)

    if _cancelled():
        return

    ul_total_bytes = max(ul_total_bytes, sum(ul_worker_bytes))
    ul_server_totals: dict[str, int] = {}
    for per_worker in ul_worker_server_bytes:
        for srv_label, srv_bytes in per_worker.items():
            if srv_bytes > 0:
                ul_server_totals[srv_label] = ul_server_totals.get(srv_label, 0) + srv_bytes
    ul_server: str | None = max(ul_server_totals, key=lambda k: ul_server_totals[k]) if ul_server_totals else None

    upload_mbps: float | None = None
    ul_peak_mbps: float | None = None
    ul_loaded_rtt_ms: float | None = None
    ul_median_ms: float | None = None
    ul_p95_ms: float | None = None
    ul_min_ms: float | None = None
    ul_max_ms: float | None = None
    ul_delta_ms: float | None = None
    ul_grade = "N/A"
    if ul_total_bytes > 0:
        if clamped_dur >= 4.0 and ul_steady_bytes > 0:
            upload_mbps = round((ul_steady_bytes * 8.0) / (ul_steady_elapsed * 1_000_000.0), 2)
        else:
            upload_mbps = round((ul_total_bytes * 8.0) / (ul_elapsed * 1_000_000.0), 2)
        peak_pool = ul_steady_mbps_samples if ul_steady_mbps_samples else ul_mbps_samples
        ul_peak_mbps = round(max(peak_pool), 2) if peak_pool else upload_mbps
        rtt_pool = ul_steady_rtts if ul_steady_rtts else ul_rtts
        if rtt_pool:
            ul_loaded_rtt_ms = round(sum(rtt_pool) / len(rtt_pool), 2)
            ul_median_ms = _compute_percentile(rtt_pool, 50.0)
            ul_p95_ms = _compute_percentile(rtt_pool, 95.0)
            ul_min_ms = round(min(rtt_pool), 2)
            ul_max_ms = round(max(rtt_pool), 2)
        if ul_loaded_rtt_ms is not None and idle_rtt_ms is not None:
            ul_delta_ms = round(max(0.0, ul_loaded_rtt_ms - idle_rtt_ms), 2)
            ul_grade = _bufferbloat_grade(ul_delta_ms)

    # --- Phase 4: Summary ---
    offline_note: str | None = None
    if dl_total_bytes <= 0 and ul_total_bytes <= 0:
        offline_note = "Offline or speed test endpoints unreachable; download and upload throughput unavailable."
    elif dl_total_bytes <= 0:
        offline_note = "Download speed endpoints unreachable or rate-limited; download throughput unavailable."
    elif ul_total_bytes <= 0:
        offline_note = "Upload speed endpoints unreachable or rate-limited; upload throughput unavailable."

    loaded_candidates = [v for v in (dl_loaded_rtt_ms, ul_loaded_rtt_ms) if v is not None]
    delta_candidates = [v for v in (dl_delta_ms, ul_delta_ms) if v is not None]
    loaded_rtt_ms = max(loaded_candidates) if loaded_candidates else None
    delta_ms = max(delta_candidates) if delta_candidates else None
    grade = _bufferbloat_grade(delta_ms) if delta_ms is not None else "N/A"

    dl_bloated = dl_delta_ms is not None and dl_delta_ms >= 30.0
    ul_bloated = ul_delta_ms is not None and ul_delta_ms >= 30.0
    if dl_bloated and ul_bloated:
        bloat_direction = "both"
    elif dl_bloated:
        bloat_direction = "download"
    elif ul_bloated:
        bloat_direction = "upload"
    else:
        bloat_direction = "none"

    capabilities = _compute_capabilities(grade, loaded_rtt_ms, download_mbps, upload_mbps)

    yield {
        "event": "done",
        "target": clean_target,
        "duration_sec": clamped_dur,
        "idle_rtt_ms": idle_rtt_ms,
        "idle_median_ms": idle_median_ms,
        "idle_p95_ms": idle_p95_ms,
        "idle_min_ms": idle_min_ms,
        "idle_max_ms": idle_max_ms,
        "idle_jitter_ms": idle_jitter_ms,
        "loaded_rtt_ms": loaded_rtt_ms,
        "delta_ms": delta_ms,
        "grade": grade,
        "bloat_direction": bloat_direction,
        "capabilities": capabilities,
        "download_mbps": download_mbps,
        "dl_peak_mbps": dl_peak_mbps,
        "dl_loaded_rtt_ms": dl_loaded_rtt_ms,
        "dl_median_ms": dl_median_ms,
        "dl_p95_ms": dl_p95_ms,
        "dl_min_ms": dl_min_ms,
        "dl_max_ms": dl_max_ms,
        "dl_delta_ms": dl_delta_ms,
        "dl_grade": dl_grade,
        "dl_server": dl_server,
        "upload_mbps": upload_mbps,
        "ul_peak_mbps": ul_peak_mbps,
        "ul_loaded_rtt_ms": ul_loaded_rtt_ms,
        "ul_median_ms": ul_median_ms,
        "ul_p95_ms": ul_p95_ms,
        "ul_min_ms": ul_min_ms,
        "ul_max_ms": ul_max_ms,
        "ul_delta_ms": ul_delta_ms,
        "ul_grade": ul_grade,
        "ul_server": ul_server,
        "offline_note": offline_note,
    }


def resolve_hostname_cached(ip: str | None) -> str | None:
    """Return a cached reverse-DNS hostname for an IP without blocking."""
    if not ip:
        return None
    cleaned = ip.strip()
    if not cleaned:
        return None
    with _RDNS_LOCK:
        return _RDNS_CACHE.get(cleaned)


def schedule_rdns_lookup(ip: str | None) -> None:
    """Schedule a background reverse-DNS lookup if the IP is not yet cached or pending."""
    if not ip:
        return
    cleaned = ip.strip()
    if not cleaned:
        return
    with _RDNS_LOCK:
        if cleaned in _RDNS_CACHE or cleaned in _RDNS_PENDING:
            return
        _RDNS_PENDING.add(cleaned)

    def _worker() -> None:
        hostname: str | None = None
        try:
            host, _, _ = socket.gethostbyaddr(cleaned)
            if host and host != cleaned:
                hostname = host
        except OSError:
            hostname = None
        finally:
            with _RDNS_LOCK:
                _RDNS_CACHE[cleaned] = hostname
                _RDNS_PENDING.discard(cleaned)

    try:
        _RDNS_EXECUTOR.submit(_worker)
    except RuntimeError:
        with _RDNS_LOCK:
            _RDNS_PENDING.discard(cleaned)


def _extract_rdap_org(data: dict[str, Any]) -> str | None:
    """Extract organization/entity name from an RDAP JSON payload."""
    entities = data.get("entities")
    if isinstance(entities, list):
        preferred_roles = ("registrant", "administrative", "technical", "abuse")
        ordered: list[dict[str, Any]] = []
        for role in preferred_roles:
            for ent in entities:
                if isinstance(ent, dict) and role in (ent.get("roles") or []):
                    ordered.append(ent)
        for ent in entities:
            if isinstance(ent, dict) and ent not in ordered:
                ordered.append(ent)

        for ent in ordered:
            vcard = ent.get("vcardArray")
            if isinstance(vcard, list) and len(vcard) >= 2 and isinstance(vcard[1], list):
                for prop in vcard[1]:
                    if isinstance(prop, list) and len(prop) >= 4 and prop[0] in ("fn", "org"):
                        val = prop[3]
                        if isinstance(val, str) and val.strip():
                            return val.strip()
            handle = ent.get("handle")
            if isinstance(handle, str) and handle.strip():
                return handle.strip()
    name = data.get("name")
    return name.strip() if isinstance(name, str) and name.strip() else None


def _extract_rdap_asn(data: dict[str, Any]) -> str | None:
    """Extract origin ASN string (e.g. 'AS13335') from an RDAP JSON payload if present."""
    for key in ("arin_originas0_originautnums", "autnums"):
        vals = data.get(key)
        if isinstance(vals, list) and vals:
            first = vals[0]
            if isinstance(first, int):
                return f"AS{first}"
            if isinstance(first, str) and first.strip():
                s = first.strip().upper()
                return s if s.startswith("AS") else f"AS{s}"
    remarks = data.get("remarks")
    if isinstance(remarks, list):
        for rem in remarks:
            if not isinstance(rem, dict):
                continue
            desc = rem.get("description")
            if isinstance(desc, list):
                for line in desc:
                    if isinstance(line, str):
                        m = re.search(r"\bAS(\d+)\b", line, re.IGNORECASE)
                        if m:
                            return f"AS{m.group(1)}"
    return None


def _extract_rdap_cidr(data: dict[str, Any]) -> str | None:
    """Extract CIDR block from an RDAP JSON payload."""
    cidrs = data.get("cidr0_cidrs")
    if isinstance(cidrs, list) and cidrs:
        first = cidrs[0]
        if isinstance(first, dict):
            prefix = first.get("v4prefix") or first.get("v6prefix")
            length = first.get("length")
            if prefix is not None and length is not None:
                return f"{prefix}/{length}"
    start = data.get("startAddress")
    end = data.get("endAddress")
    if isinstance(start, str) and isinstance(end, str) and start and end:
        return f"{start} - {end}"
    return None


def lookup_ip_rdap(ip: str) -> dict[str, Any]:
    """Look up ASN/Org/CIDR metadata for an IP, returning local info immediately for non-public IPs."""
    cleaned = ip.strip()
    addr = ipaddress.ip_address(cleaned)
    norm_ip = str(addr)

    with _RDAP_LOCK:
        cached = _RDAP_CACHE.get(norm_ip)
        if cached is not None:
            return dict(cached)

    local_result: dict[str, Any] | None = None
    if isinstance(addr, ipaddress.IPv4Address) and addr in _CGNAT_NETWORK:
        local_result = {
            "ip": norm_ip,
            "org": "CGNAT (RFC 6598)",
            "name": "Shared Address Space",
            "country": None,
            "cidr": "100.64.0.0/10",
            "asn": None,
            "source": "local",
        }
    elif addr.is_loopback:
        local_result = {
            "ip": norm_ip,
            "org": "Loopback",
            "name": "Loopback",
            "country": None,
            "cidr": "127.0.0.0/8" if addr.version == 4 else "::1/128",
            "asn": None,
            "source": "local",
        }
    elif addr.is_link_local:
        local_result = {
            "ip": norm_ip,
            "org": "Link-Local",
            "name": "Link-Local",
            "country": None,
            "cidr": "169.254.0.0/16" if addr.version == 4 else "fe80::/10",
            "asn": None,
            "source": "local",
        }
    elif addr.is_private or addr.is_reserved or addr.is_multicast:
        local_result = {
            "ip": norm_ip,
            "org": "Private Network (LAN)",
            "name": "Private Network",
            "country": None,
            "cidr": None,
            "asn": None,
            "source": "local",
        }

    if local_result is not None:
        with _RDAP_LOCK:
            _RDAP_CACHE[norm_ip] = dict(local_result)
        return local_result

    req = urllib.request.Request(
        f"https://rdap.org/ip/{norm_ip}",
        headers={
            "Accept": "application/rdap+json, application/json",
            "User-Agent": "StillUp-Diagnostics/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        data = json.loads(raw)
        if not isinstance(data, dict):
            data = {}
        result = {
            "ip": norm_ip,
            "org": _extract_rdap_org(data),
            "name": data.get("name") if isinstance(data.get("name"), str) else None,
            "country": data.get("country") if isinstance(data.get("country"), str) else None,
            "cidr": _extract_rdap_cidr(data),
            "asn": _extract_rdap_asn(data),
            "source": "rdap.org",
        }
        with _RDAP_LOCK:
            _RDAP_CACHE[norm_ip] = dict(result)
        return result
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError):
        return {
            "ip": norm_ip,
            "org": None,
            "name": None,
            "country": None,
            "cidr": None,
            "asn": None,
            "source": "error",
        }


class RoutePlotSession:
    """Continuous PingPlotter-style multi-hop latency/loss/route-change session."""

    RING_CAPACITY = 3600

    def __init__(
        self,
        target: str,
        interval_sec: float = 2.5,
        max_hops: int = 0,
        stop_after_timeouts: int = 5,
        timeout_sec: float = 1.5,
        resolve_dns: bool = True,
        rediscover_every: int = 20,
        session_id: str | None = None,
    ) -> None:
        self.target = validate_target(target)
        self.session_id = session_id or uuid.uuid4().hex[:12]
        self.interval_sec = max(0.5, min(60.0, float(interval_sec)))
        self.max_hops = 0 if int(max_hops) <= 0 else max(1, min(255, int(max_hops)))
        self.stop_after_timeouts = max(0, int(stop_after_timeouts))
        self.timeout_sec = max(0.2, min(10.0, float(timeout_sec)))
        self.resolve_dns = bool(resolve_dns)
        self.rediscover_every = max(0, int(rediscover_every))

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._wake_event = threading.Event()
        self._state = "running"
        self._rediscover_requested = False
        self._pending_events: deque[tuple[str, dict[str, Any]]] = deque()

        self._resolved_ip: str | None = _resolve_target_ip(self.target)
        self._hops: list[dict[str, Any]] = []
        self._timestamps: deque[str] = deque(maxlen=self.RING_CAPACITY)
        self._annotations: list[dict[str, Any]] = []
        self._route_changes: list[dict[str, Any]] = []
        self._cycle = 0

    def _queue_status_locked(self) -> None:
        self._pending_events.append(
            (
                "status",
                {
                    "session_id": self.session_id,
                    "state": self._state,
                    "interval_sec": self.interval_sec,
                    "cycle": self._cycle,
                },
            )
        )

    def pause(self) -> None:
        with self._lock:
            if self._state != "stopped":
                self._state = "paused"
                self._queue_status_locked()
        self._wake_event.set()

    def resume(self) -> None:
        with self._lock:
            if self._state != "stopped":
                self._state = "running"
                self._queue_status_locked()
        self._wake_event.set()

    def stop(self) -> None:
        with self._lock:
            self._state = "stopped"
            self._queue_status_locked()
        self._stop_event.set()
        self._wake_event.set()

    def reset(self) -> None:
        with self._lock:
            self._cycle = 0
            self._timestamps.clear()
            self._annotations.clear()
            self._route_changes.clear()
            for rec in self._hops:
                rec["sent"] = 0
                rec["received"] = 0
                rec["cur_ms"] = None
                rec["rtts"].clear()
            self._queue_status_locked()
        self._wake_event.set()

    def request_rediscover(self) -> None:
        with self._lock:
            self._rediscover_requested = True
        self._wake_event.set()

    def set_interval(self, sec: float) -> float:
        clamped = max(0.5, min(60.0, float(sec)))
        with self._lock:
            self.interval_sec = clamped
            self._queue_status_locked()
        self._wake_event.set()
        return clamped

    def add_annotation(
        self,
        text: str,
        hop: int | None = None,
        timestamp_utc: str | None = None,
    ) -> dict[str, Any]:
        cleaned = text.strip()
        if not cleaned:
            raise ValueError("Annotation text cannot be empty.")
        ts = timestamp_utc or datetime.now(timezone.utc).isoformat()
        ann = {
            "id": uuid.uuid4().hex[:8],
            "timestamp_utc": ts,
            "hop": int(hop) if hop is not None else None,
            "text": cleaned,
        }
        with self._lock:
            self._annotations.append(ann)
            self._pending_events.append(("annotation", dict(ann)))
        self._wake_event.set()
        return dict(ann)

    def _format_hops_locked(self) -> list[dict[str, Any]]:
        formatted: list[dict[str, Any]] = []
        for rec in self._hops:
            ip = rec["ip"]
            sent = int(rec["sent"])
            received = int(rec["received"])
            loss_pct = round(((sent - received) / sent) * 100.0, 1) if sent > 0 else 0.0
            valid_rtts = [r for r in rec["rtts"] if r is not None]
            cur_ms = rec["cur_ms"]
            avg_ms = round(sum(valid_rtts) / len(valid_rtts), 2) if valid_rtts else None
            min_ms = round(min(valid_rtts), 2) if valid_rtts else None
            max_ms = round(max(valid_rtts), 2) if valid_rtts else None
            jitter = calculate_jitter(valid_rtts) if len(valid_rtts) >= 2 else None
            jitter_ms = round(jitter, 2) if jitter is not None else None
            hostname = resolve_hostname_cached(ip) if (self.resolve_dns and ip) else None
            formatted.append(
                {
                    "hop": rec["hop"],
                    "ip": ip,
                    "hostname": hostname,
                    "zone": classify_hop_zone(ip, self._resolved_ip),
                    "sent": sent,
                    "received": received,
                    "loss_pct": loss_pct,
                    "cur_ms": cur_ms,
                    "avg_ms": avg_ms,
                    "min_ms": min_ms,
                    "max_ms": max_ms,
                    "jitter_ms": jitter_ms,
                }
            )
        analyze_hop_losses(formatted)
        return formatted

    def get_snapshot(self) -> dict[str, Any]:
        with self._lock:
            hops = self._format_hops_locked()
            for hop_summary, rec in zip(hops, self._hops):
                hop_summary["samples"] = list(rec["rtts"])
            return {
                "session_id": self.session_id,
                "target": self.target,
                "resolved_ip": self._resolved_ip,
                "state": self._state,
                "cycle": self._cycle,
                "interval_sec": self.interval_sec,
                "max_hops": self.max_hops,
                "stop_after_timeouts": self.stop_after_timeouts,
                "resolve_dns": self.resolve_dns,
                "hops": hops,
                "timestamps": list(self._timestamps),
                "annotations": [dict(a) for a in self._annotations],
                "route_changes": [dict(rc) for rc in self._route_changes],
            }

    def export_csv(self) -> str:
        snap = self.get_snapshot()
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(
            [
                "timestamp_utc",
                "cycle",
                "hop",
                "ip",
                "hostname",
                "zone",
                "rtt_ms",
                "loss_pct",
                "loss_kind",
                "is_root_cause",
            ]
        )
        timestamps: list[str] = snap["timestamps"]
        hops: list[dict[str, Any]] = snap["hops"]
        for idx, ts in enumerate(timestamps):
            for h in hops:
                samples: list[float | None] = h.get("samples", [])
                rtt_val = samples[idx] if idx < len(samples) else None
                writer.writerow(
                    [
                        ts,
                        idx + 1,
                        h["hop"],
                        h["ip"] or "*",
                        h["hostname"] or "",
                        h["zone"],
                        "" if rtt_val is None else rtt_val,
                        h["loss_pct"],
                        h["loss_kind"],
                        h["is_root_cause"],
                    ]
                )
        return buf.getvalue()

    def _run_discovery(self, reason: str) -> list[tuple[str, dict[str, Any]]]:
        events: list[tuple[str, dict[str, Any]]] = []
        with self._lock:
            cycle_now = self._cycle
        events.append(
            (
                "discovering",
                {
                    "session_id": self.session_id,
                    "target": self.target,
                    "cycle": cycle_now,
                    "reason": reason,
                },
            )
        )

        discovered = list(
            _call_iter_traceroute(
                self.target,
                max_hops=self.max_hops,
                timeout_sec=self.timeout_sec,
                resolve_dns=False,
                cancel_event=self._stop_event,
                stop_after_timeouts=self.stop_after_timeouts,
            )
        )
        if self._stop_event.is_set():
            return events

        if self.resolve_dns:
            for thop in discovered:
                if thop.ip:
                    schedule_rdns_lookup(thop.ip)

        new_ips = [thop.ip for thop in discovered]
        with self._lock:
            if not self._resolved_ip:
                self._resolved_ip = _resolve_target_ip(self.target)
            old_ips = [rec["ip"] for rec in self._hops]
            old_by_key = {(rec["hop"], rec["ip"]): rec for rec in self._hops}

            new_hops: list[dict[str, Any]] = []
            for thop in discovered:
                existing = old_by_key.get((thop.hop, thop.ip))
                if existing is not None:
                    new_hops.append(existing)
                else:
                    new_hops.append(
                        {
                            "hop": thop.hop,
                            "ip": thop.ip,
                            "sent": 0,
                            "received": 0,
                            "cur_ms": None,
                            "rtts": deque(maxlen=self.RING_CAPACITY),
                        }
                    )
            self._hops = new_hops
            formatted = self._format_hops_locked()

            if old_ips and old_ips != new_ips:
                change = {
                    "session_id": self.session_id,
                    "cycle": self._cycle,
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                    "old_ips": old_ips,
                    "new_ips": new_ips,
                    "hops": formatted,
                }
                self._route_changes.append(change)
                events.append(("route_change", change))

        events.append(
            (
                "route_ready",
                {
                    "session_id": self.session_id,
                    "target": self.target,
                    "resolved_ip": self._resolved_ip,
                    "hop_count": len(formatted),
                    "hops": formatted,
                },
            )
        )
        return events

    def run_events(self) -> Iterator[tuple[str, dict[str, Any]]]:
        """Yield SSE (event_name, payload) tuples for the life of the RoutePlotSession."""
        with self._lock:
            start_payload = {
                "session_id": self.session_id,
                "target": self.target,
                "resolved_ip": self._resolved_ip,
                "interval_sec": self.interval_sec,
                "max_hops": self.max_hops,
                "stop_after_timeouts": self.stop_after_timeouts,
                "resolve_dns": self.resolve_dns,
                "state": self._state,
            }
        yield ("start", start_payload)

        for ev in self._run_discovery("initial"):
            yield ev

        use_tcp = [False]

        async def _probe_hops(ips: list[str | None]) -> list[float | None]:
            coros = []
            for ip in ips:
                if ip:
                    coros.append(_probe_once_async(ip, self.timeout_sec, use_tcp))
                else:
                    async def _none() -> None:
                        return None
                    coros.append(_none())
            return list(await asyncio.gather(*coros))

        while not self._stop_event.is_set():
            # Drain queued control/annotation events first
            while True:
                with self._lock:
                    ev = self._pending_events.popleft() if self._pending_events else None
                if ev is None:
                    break
                yield ev

            with self._lock:
                state = self._state
                rediscover = self._rediscover_requested
                if rediscover:
                    self._rediscover_requested = False
                cycle_now = self._cycle

            if state == "stopped" or self._stop_event.is_set():
                break

            if state == "paused":
                self._wake_event.wait(timeout=0.5)
                self._wake_event.clear()
                continue

            if rediscover:
                for ev in self._run_discovery("manual"):
                    yield ev
                if self._stop_event.is_set():
                    break
            elif self.rediscover_every > 0 and cycle_now > 0 and (cycle_now % self.rediscover_every == 0):
                for ev in self._run_discovery("periodic"):
                    yield ev
                if self._stop_event.is_set():
                    break

            with self._lock:
                hop_ips = [rec["ip"] for rec in self._hops]

            if not hop_ips:
                self._wake_event.wait(timeout=self.interval_sec)
                self._wake_event.clear()
                continue

            sample_rtts = asyncio.run(_probe_hops(hop_ips))
            if self._stop_event.is_set():
                break

            ts = datetime.now(timezone.utc).isoformat()
            with self._lock:
                self._cycle += 1
                self._timestamps.append(ts)
                for rec, rtt in zip(self._hops, sample_rtts):
                    rec["sent"] += 1
                    rec["cur_ms"] = rtt
                    rec["rtts"].append(rtt)
                    if rtt is not None:
                        rec["received"] += 1
                formatted = self._format_hops_locked()
                payload = {
                    "session_id": self.session_id,
                    "target": self.target,
                    "resolved_ip": self._resolved_ip,
                    "state": self._state,
                    "cycle": self._cycle,
                    "timestamp_utc": ts,
                    "hops": formatted,
                    "sample_rtts": sample_rtts,
                }

            yield ("sample", payload)

            with self._lock:
                wait_sec = self.interval_sec
            self._wake_event.wait(timeout=wait_sec)
            self._wake_event.clear()

        with self._lock:
            self._state = "stopped"
            done_payload = {
                "session_id": self.session_id,
                "target": self.target,
                "state": "stopped",
                "cycles": self._cycle,
            }
        yield ("done", done_payload)
