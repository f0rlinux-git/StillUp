"""Live Ping and Traceroute diagnostics engine for StillUp.

Author: f0rlinux
"""

from __future__ import annotations

import asyncio
import ipaddress
import platform
import re
import subprocess
import threading
import time
import urllib.error
import urllib.request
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


class _CountingUploadStream:
    """Memory-efficient file-like stream that counts uploaded bytes per chunk."""

    def __init__(
        self,
        total_bytes: int,
        counter: list[int],
        lock: threading.Lock,
        stop_event: threading.Event,
    ) -> None:
        self._total = total_bytes
        self._sent = 0
        self._counter = counter
        self._lock = lock
        self._stop = stop_event

    def read(self, size: int = -1) -> bytes:
        if self._stop.is_set() or self._sent >= self._total:
            return b""
        remaining = self._total - self._sent
        chunk_len = remaining if size is None or size < 0 else min(remaining, size)
        chunk_len = min(chunk_len, 65536)
        self._sent += chunk_len
        with self._lock:
            self._counter[0] += chunk_len
        return b"0" * chunk_len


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
    dl_streams: int = 6,
    ul_streams: int = 4,
) -> Iterator[dict[str, Any]]:
    """Measure idle vs full-saturation Download + Upload latency (bufferbloat)."""
    clean_target = validate_target(target)
    clamped_dur = max(0.3, min(30.0, float(duration_sec)))
    clamped_idle = max(0.2, min(10.0, float(idle_sec)))
    probe_step = 0.25 if clamped_dur >= 1.0 else 0.08
    idle_step = 0.25 if clamped_idle >= 1.0 else 0.08
    total_all_sec = clamped_idle + (2.0 * clamped_dur)
    use_tcp = [False]

    def _cancelled() -> bool:
        return cancel_event is not None and cancel_event.is_set()

    def _run_probe_loop(
        phase_name: str,
        phase_dur: float,
        base_offset: float,
        bytes_counter: list[int] | None = None,
        bytes_lock: threading.Lock | None = None,
        step_sec: float = 0.25,
    ) -> Iterator[dict[str, Any]]:
        rtts: list[float] = []
        mbps_samples: list[float] = []
        phase_start = time.perf_counter()
        last_bytes = 0
        last_t = phase_start

        async def _probe_single() -> float | None:
            return await _probe_once_async(clean_target, 1.5, use_tcp)

        loop = asyncio.new_event_loop()
        try:
            while True:
                if _cancelled():
                    break
                now = time.perf_counter()
                elapsed = now - phase_start
                if elapsed >= phase_dur and len(rtts) >= 1:
                    break

                rtt = loop.run_until_complete(_probe_single())
                if rtt is not None:
                    rtts.append(rtt)

                now2 = time.perf_counter()
                elapsed2 = min(phase_dur, now2 - phase_start)
                inst_mbps = 0.0
                if bytes_counter is not None and bytes_lock is not None:
                    with bytes_lock:
                        cur_bytes = bytes_counter[0]
                    dt = max(0.02, now2 - last_t)
                    delta_b = max(0, cur_bytes - last_bytes)
                    inst_mbps = round((delta_b * 8.0) / (dt * 1_000_000.0), 2)
                    mbps_samples.append(inst_mbps)
                    last_bytes = cur_bytes
                    last_t = now2

                overall_progress = min(99, max(1, int(((base_offset + elapsed2) / total_all_sec) * 100)))
                yield {
                    "event": "sample",
                    "phase": phase_name,
                    "elapsed_sec": round(elapsed2, 2),
                    "total_sec": round(phase_dur, 2),
                    "progress_pct": overall_progress,
                    "rtt_ms": round(rtt, 2) if rtt is not None else None,
                    "dl_mbps": inst_mbps if phase_name == "download" else 0.0,
                    "ul_mbps": inst_mbps if phase_name == "upload" else 0.0,
                }

                if elapsed2 >= phase_dur:
                    break
                time.sleep(min(step_sec, max(0.02, phase_dur - elapsed2)))
        finally:
            loop.close()

        yield {
            "event": "_phase_result",
            "rtts": rtts,
            "mbps_samples": mbps_samples,
            "elapsed": max(0.01, time.perf_counter() - phase_start),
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

    dl_bytes = [0]
    dl_lock = threading.Lock()
    dl_errors: list[str] = []
    dl_stop = threading.Event()

    def _dl_worker() -> None:
        while not dl_stop.is_set() and not _cancelled():
            try:
                req = urllib.request.Request(_CLOUDFLARE_DOWN_URL, headers={"User-Agent": "StillUp/0.1"})
                with urllib.request.urlopen(req, timeout=8.0) as resp:
                    while not dl_stop.is_set() and not _cancelled():
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        with dl_lock:
                            dl_bytes[0] += len(chunk)
            except Exception as exc:
                with dl_lock:
                    dl_errors.append(str(exc))
                break

    dl_threads = [
        threading.Thread(target=_dl_worker, name=f"stillup-bb-dl-{i}", daemon=True)
        for i in range(max(1, dl_streams))
    ]
    for th in dl_threads:
        th.start()

    dl_rtts: list[float] = []
    dl_mbps_samples: list[float] = []
    dl_elapsed = clamped_dur
    for item in _run_probe_loop("download", clamped_dur, clamped_idle, dl_bytes, dl_lock, step_sec=probe_step):
        if item["event"] == "_phase_result":
            dl_rtts = item["rtts"]
            dl_mbps_samples = item["mbps_samples"]
            dl_elapsed = item["elapsed"]
        else:
            yield item

    dl_stop.set()
    for th in dl_threads:
        th.join(timeout=2.0)

    if _cancelled():
        return

    download_mbps: float | None = None
    dl_peak_mbps: float | None = None
    dl_loaded_rtt_ms: float | None = None
    dl_delta_ms: float | None = None
    dl_grade = "N/A"
    if dl_bytes[0] > 0:
        download_mbps = round((dl_bytes[0] * 8.0) / (dl_elapsed * 1_000_000.0), 2)
        dl_peak_mbps = round(max(dl_mbps_samples), 2) if dl_mbps_samples else download_mbps
        if dl_rtts:
            dl_loaded_rtt_ms = round(sum(dl_rtts) / len(dl_rtts), 2)
        if dl_loaded_rtt_ms is not None and idle_rtt_ms is not None:
            dl_delta_ms = round(max(0.0, dl_loaded_rtt_ms - idle_rtt_ms), 2)
            dl_grade = _bufferbloat_grade(dl_delta_ms)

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

    ul_bytes = [0]
    ul_lock = threading.Lock()
    ul_errors: list[str] = []
    ul_stop = threading.Event()
    ul_payload_size = 2 * 1024 * 1024

    def _ul_worker() -> None:
        while not ul_stop.is_set() and not _cancelled():
            try:
                stream = _CountingUploadStream(ul_payload_size, ul_bytes, ul_lock, ul_stop)
                req = urllib.request.Request(
                    _CLOUDFLARE_UP_URL,
                    data=stream,  # type: ignore[arg-type]
                    method="POST",
                    headers={
                        "Content-Length": str(ul_payload_size),
                        "Content-Type": "application/octet-stream",
                        "User-Agent": "StillUp/0.1",
                    },
                )
                with urllib.request.urlopen(req, timeout=8.0) as resp:
                    resp.read(1024)
            except Exception as exc:
                with ul_lock:
                    ul_errors.append(str(exc))
                break

    ul_threads = [
        threading.Thread(target=_ul_worker, name=f"stillup-bb-ul-{i}", daemon=True)
        for i in range(max(1, ul_streams))
    ]
    for th in ul_threads:
        th.start()

    ul_rtts: list[float] = []
    ul_mbps_samples: list[float] = []
    ul_elapsed = clamped_dur
    for item in _run_probe_loop(
        "upload", clamped_dur, clamped_idle + clamped_dur, ul_bytes, ul_lock, step_sec=probe_step
    ):
        if item["event"] == "_phase_result":
            ul_rtts = item["rtts"]
            ul_mbps_samples = item["mbps_samples"]
            ul_elapsed = item["elapsed"]
        else:
            yield item

    ul_stop.set()
    for th in ul_threads:
        th.join(timeout=2.0)

    if _cancelled():
        return

    upload_mbps: float | None = None
    ul_peak_mbps: float | None = None
    ul_loaded_rtt_ms: float | None = None
    ul_delta_ms: float | None = None
    ul_grade = "N/A"
    if ul_bytes[0] > 0:
        upload_mbps = round((ul_bytes[0] * 8.0) / (ul_elapsed * 1_000_000.0), 2)
        ul_peak_mbps = round(max(ul_mbps_samples), 2) if ul_mbps_samples else upload_mbps
        if ul_rtts:
            ul_loaded_rtt_ms = round(sum(ul_rtts) / len(ul_rtts), 2)
        if ul_loaded_rtt_ms is not None and idle_rtt_ms is not None:
            ul_delta_ms = round(max(0.0, ul_loaded_rtt_ms - idle_rtt_ms), 2)
            ul_grade = _bufferbloat_grade(ul_delta_ms)

    # --- Phase 4: Summary ---
    offline_note: str | None = None
    if dl_bytes[0] <= 0 and ul_bytes[0] <= 0:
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
