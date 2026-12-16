"""Live Ping and Traceroute diagnostics engine for StillUp.

Author: f0rlinux
"""

from __future__ import annotations

import asyncio
import http.client
import ipaddress
import platform
import re
import socket
import ssl
import subprocess
import threading
import time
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


def iter_traceroute(
    target: str,
    max_hops: int = 20,
    timeout_sec: float = 2.0,
    resolve_dns: bool = False,
    cancel_event: threading.Event | None = None,
) -> Iterator[TracerouteHop]:
    """Run tracert/traceroute safely (shell=False) and yield parsed TracerouteHop objects live."""
    clean_target = validate_target(target)
    clamped_hops = max(1, min(40, int(max_hops)))
    clamped_timeout = max(0.2, min(10.0, float(timeout_sec)))

    system = platform.system().lower()
    if system == "windows":
        cmd = [
            "tracert",
            *([] if resolve_dns else ["-d"]),
            "-h",
            str(clamped_hops),
            "-w",
            str(max(200, int(clamped_timeout * 1000))),
            clean_target,
        ]
    else:
        cmd = [
            "traceroute",
            *([] if resolve_dns else ["-n"]),
            "-m",
            str(clamped_hops),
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

    try:
        assert proc.stdout is not None
        for raw_line in proc.stdout:
            if cancel_event is not None and cancel_event.is_set():
                break
            hop = parse_traceroute_line(raw_line)
            if hop is not None:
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
    return formatted


def iter_mtr(
    target: str,
    cycles: int = 5,
    max_hops: int = 20,
    timeout_sec: float = 1.5,
    cancel_event: threading.Event | None = None,
) -> Iterator[dict[str, Any]]:
    """Run an MTR-style multi-cycle hop latency/loss probe and yield per-cycle stats."""
    clean_target = validate_target(target)
    clamped_cycles = max(1, min(20, int(cycles)))
    clamped_hops = max(1, min(40, int(max_hops)))
    clamped_timeout = max(0.2, min(10.0, float(timeout_sec)))

    hop_records: list[dict[str, Any]] = []
    for thop in iter_traceroute(
        clean_target,
        max_hops=clamped_hops,
        timeout_sec=clamped_timeout,
        resolve_dns=False,
        cancel_event=cancel_event,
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

    for cycle_num in range(2, clamped_cycles + 1):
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


def _bufferbloat_grade(delta_ms: float | None) -> str:
    if delta_ms is None:
        return "N/A"
    if delta_ms < 5.0:
        return "A+"
    if delta_ms < 15.0:
        return "A"
    if delta_ms < 30.0:
        return "B"
    if delta_ms < 60.0:
        return "C"
    if delta_ms < 150.0:
        return "D"
    return "F"


_CLOUDFLARE_DOWN_URL = "https://speed.cloudflare.com/__down?bytes=25000000"
_CLOUDFLARE_UP_URL = "https://speed.cloudflare.com/__up"
_CLOUDFLARE_HOST = "speed.cloudflare.com"
_CLOUDFLARE_PORT = 443
_CLOUDFLARE_DOWN_PATH = "/__down?bytes=50000000"
_CLOUDFLARE_UP_PATH = "/__up"
_DL_CHUNK_BYTES = 262_144
_UL_CHUNK_BYTES = 65_536
_UL_PAYLOAD_BYTES = 16 * 1024 * 1024
_UPLOAD_CHUNK = b"\x00" * _UL_CHUNK_BYTES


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
    idle_sec: float = 3.0,
    dl_streams: int = 12,
    ul_streams: int = 8,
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
    idle_p95_ms = _compute_percentile(idle_rtts, 95.0)
    idle_jitter_ms = round(calculate_jitter(idle_rtts) or 0.0, 2) if len(idle_rtts) >= 2 else None

    # Best-effort DNS warm-up before download phase
    try:
        socket.getaddrinfo(_CLOUDFLARE_HOST, _CLOUDFLARE_PORT, type=socket.SOCK_STREAM)
    except OSError:
        pass

    # --- Phase 2: Download Saturation ---
    yield {
        "event": "phase",
        "phase": "download",
        "progress": int((clamped_idle / total_all_sec) * 100),
        "target": clean_target,
        "idle_rtt_ms": idle_rtt_ms,
        "idle_jitter_ms": idle_jitter_ms,
        "duration_sec": clamped_dur,
    }

    n_dl = max(1, int(dl_streams))
    dl_worker_bytes = [0] * n_dl
    dl_stop = threading.Event()
    dl_registry = _ConnectionRegistry()
    io_timeout = min(3.5, max(1.5, clamped_dur))

    def _dl_worker(idx: int) -> None:
        buf = bytearray(_DL_CHUNK_BYTES)
        conn: http.client.HTTPSConnection | None = None
        consecutive_errors = 0

        try:
            while not dl_stop.is_set() and not _cancelled():
                try:
                    if conn is None:
                        conn = _open_https_connection(
                            _CLOUDFLARE_HOST,
                            _CLOUDFLARE_PORT,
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
                        _CLOUDFLARE_DOWN_PATH,
                        headers={
                            "Host": _CLOUDFLARE_HOST,
                            "User-Agent": "StillUp/0.1",
                            "Accept-Encoding": "identity",
                            "Connection": "keep-alive",
                        },
                    )
                    resp = conn.getresponse()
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
                    if dl_stop.is_set() or _cancelled():
                        break
                    consecutive_errors += 1
                    if consecutive_errors >= 5:
                        break
                    dl_stop.wait(min(0.5, 0.12 * consecutive_errors))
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
    download_mbps: float | None = None
    dl_peak_mbps: float | None = None
    dl_loaded_rtt_ms: float | None = None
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
        if dl_loaded_rtt_ms is not None and idle_rtt_ms is not None:
            dl_delta_ms = round(max(0.0, dl_loaded_rtt_ms - idle_rtt_ms), 2)
            dl_grade = _bufferbloat_grade(dl_delta_ms)

    # Brief interruptible drain so router download queue clears before upload begins
    if clamped_dur >= 2.0 and not _cancelled():
        _sleep_interruptible(0.4)
        if _cancelled():
            return

    # --- Phase 3: Upload Saturation ---
    yield {
        "event": "phase",
        "phase": "upload",
        "progress": int(((clamped_idle + clamped_dur) / total_all_sec) * 100),
        "target": clean_target,
        "download_mbps": download_mbps,
        "dl_loaded_rtt_ms": dl_loaded_rtt_ms,
        "dl_delta_ms": dl_delta_ms,
        "dl_grade": dl_grade,
        "duration_sec": clamped_dur,
    }

    n_ul = max(1, int(ul_streams))
    ul_worker_bytes = [0] * n_ul
    ul_stop = threading.Event()
    ul_registry = _ConnectionRegistry()
    ul_payload_size = _UL_PAYLOAD_BYTES
    ul_view = memoryview(_UPLOAD_CHUNK)

    def _ul_worker(idx: int) -> None:
        conn: http.client.HTTPSConnection | None = None
        consecutive_errors = 0

        try:
            while not ul_stop.is_set() and not _cancelled():
                try:
                    if conn is None:
                        conn = _open_https_connection(
                            _CLOUDFLARE_HOST,
                            _CLOUDFLARE_PORT,
                            timeout=io_timeout,
                            ssl_context=ssl_ctx,
                        )
                        if not ul_registry.register(conn):
                            _force_close_conn(conn)
                            conn = None
                            break

                    conn.putrequest("POST", _CLOUDFLARE_UP_PATH, skip_host=True)
                    conn.putheader("Host", _CLOUDFLARE_HOST)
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
                        consecutive_errors = 0

                    if aborted:
                        ul_registry.unregister(conn)
                        _force_close_conn(conn)
                        conn = None
                        break

                    resp = conn.getresponse()
                    resp.read(1024)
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
                    if ul_stop.is_set() or _cancelled():
                        break
                    consecutive_errors += 1
                    if consecutive_errors >= 5:
                        break
                    ul_stop.wait(min(0.5, 0.12 * consecutive_errors))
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
    upload_mbps: float | None = None
    ul_peak_mbps: float | None = None
    ul_loaded_rtt_ms: float | None = None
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
        if ul_loaded_rtt_ms is not None and idle_rtt_ms is not None:
            ul_delta_ms = round(max(0.0, ul_loaded_rtt_ms - idle_rtt_ms), 2)
            ul_grade = _bufferbloat_grade(ul_delta_ms)

    # --- Phase 4: Summary ---
    offline_note: str | None = None
    if dl_total_bytes <= 0 and ul_total_bytes <= 0:
        offline_note = "Offline or Cloudflare speed endpoints unreachable; throughput unavailable."

    loaded_candidates = [v for v in (dl_loaded_rtt_ms, ul_loaded_rtt_ms) if v is not None]
    delta_candidates = [v for v in (dl_delta_ms, ul_delta_ms) if v is not None]
    loaded_rtt_ms = max(loaded_candidates) if loaded_candidates else None
    delta_ms = max(delta_candidates) if delta_candidates else None
    grade = _bufferbloat_grade(delta_ms) if delta_ms is not None else "N/A"

    yield {
        "event": "done",
        "target": clean_target,
        "duration_sec": clamped_dur,
        "idle_rtt_ms": idle_rtt_ms,
        "idle_p95_ms": idle_p95_ms,
        "idle_jitter_ms": idle_jitter_ms,
        "loaded_rtt_ms": loaded_rtt_ms,
        "delta_ms": delta_ms,
        "grade": grade,
        "download_mbps": download_mbps,
        "dl_peak_mbps": dl_peak_mbps,
        "dl_loaded_rtt_ms": dl_loaded_rtt_ms,
        "dl_delta_ms": dl_delta_ms,
        "dl_grade": dl_grade,
        "upload_mbps": upload_mbps,
        "ul_peak_mbps": ul_peak_mbps,
        "ul_loaded_rtt_ms": ul_loaded_rtt_ms,
        "ul_delta_ms": ul_delta_ms,
        "ul_grade": ul_grade,
        "offline_note": offline_note,
    }
