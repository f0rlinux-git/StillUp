"""Cross-platform gateway discovery and async ICMP/TCP network prober."""

from __future__ import annotations

import asyncio
import ctypes
import platform
import random
import socket
import struct
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from icmplib import ICMPLibError, SocketPermissionError, async_ping


@dataclass(slots=True)
class TargetProbeResult:
    """Result of probing a single target within a probe cycle."""

    target: str
    target_type: str  # "gateway" | "public" | "dns"
    reachable: bool
    rtt_ms: float | None
    jitter_ms: float | None
    packet_loss_pct: float
    probe_method: str  # "icmp" | "tcp" | "dns" | "none"


@dataclass(slots=True)
class ProbeCycleResult:
    """Combined dual-layer probe results for a single timestamped cycle."""

    timestamp_utc: str
    gateway_result: TargetProbeResult | None
    public_results: list[TargetProbeResult]
    dns_results: list[TargetProbeResult] = field(default_factory=list)


def calculate_jitter(rtts: Sequence[float]) -> float | None:
    """Calculate jitter as the mean absolute difference between consecutive RTTs.

    Returns None when fewer than 1 RTT sample is available, and 0.0 for a single sample.
    """
    if not rtts:
        return None
    if len(rtts) == 1:
        return 0.0
    diffs = [abs(rtts[i] - rtts[i - 1]) for i in range(1, len(rtts))]
    return sum(diffs) / len(diffs)


def _detect_gateway_windows() -> str | None:
    """Detect the Windows default gateway via iphlpapi.GetBestRoute (zero subprocesses)."""

    class _MibIpForwardRow(ctypes.Structure):
        _fields_ = [
            ("dwForwardDest", ctypes.c_ulong),
            ("dwForwardMask", ctypes.c_ulong),
            ("dwForwardPolicy", ctypes.c_ulong),
            ("dwForwardNextHop", ctypes.c_ulong),
            ("dwForwardIfIndex", ctypes.c_ulong),
            ("dwForwardType", ctypes.c_ulong),
            ("dwForwardProto", ctypes.c_ulong),
            ("dwForwardAge", ctypes.c_ulong),
            ("dwForwardNextHopAS", ctypes.c_ulong),
            ("dwForwardMetric1", ctypes.c_ulong),
            ("dwForwardMetric2", ctypes.c_ulong),
            ("dwForwardMetric3", ctypes.c_ulong),
            ("dwForwardMetric4", ctypes.c_ulong),
            ("dwForwardMetric5", ctypes.c_ulong),
        ]

    try:
        iphlpapi = ctypes.windll.iphlpapi  # type: ignore[attr-defined]
        row = _MibIpForwardRow()
        dest_ip = struct.unpack("=I", socket.inet_aton("8.8.8.8"))[0]
        rc = iphlpapi.GetBestRoute(dest_ip, 0, ctypes.byref(row))
        if rc != 0:
            return None
        gateway = socket.inet_ntoa(struct.pack("=I", row.dwForwardNextHop))
        if gateway == "0.0.0.0":
            return None
        return gateway
    except Exception:
        return None


def _detect_gateway_linux() -> str | None:
    """Detect the Linux default gateway by reading /proc/net/route."""
    route_file = Path("/proc/net/route")
    if not route_file.exists():
        return None
    try:
        lines = route_file.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None

    for line in lines[1:]:
        fields = line.strip().split()
        if len(fields) < 4:
            continue
        destination_hex, gateway_hex, flags_hex = fields[1], fields[2], fields[3]
        try:
            flags = int(flags_hex, 16)
        except ValueError:
            continue
        # RTF_UP (0x1) | RTF_GATEWAY (0x2) == 0x3 and default route 00000000
        if destination_hex == "00000000" and (flags & 0x3) == 0x3:
            try:
                packed = bytes.fromhex(gateway_hex)
                if len(packed) != 4:
                    continue
                # /proc/net/route stores IPv4 in host-endian hex on little-endian systems
                addr_int = int(gateway_hex, 16)
                gateway = socket.inet_ntoa(struct.pack("=I", addr_int))
                if gateway != "0.0.0.0":
                    return gateway
            except ValueError:
                continue
    return None


def detect_default_gateway() -> str | None:
    """Auto-detect the local default gateway IP address cross-platform.

    Returns None if no default route is currently available.
    """
    system = platform.system().lower()
    if system == "windows":
        return _detect_gateway_windows()
    if system == "linux":
        return _detect_gateway_linux()
    return None


async def _tcp_connect_rtt_ms(host: str, port: int, timeout_sec: float) -> float | None:
    """Measure TCP handshake RTT in ms.

    A ConnectionRefusedError (TCP RST) still proves the host is reachable on the
    network and yields an accurate round-trip time, which is essential for local
    gateways that do not expose port 443.
    """
    start = time.perf_counter()
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=timeout_sec,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass
        del reader
        return elapsed_ms
    except ConnectionRefusedError:
        return (time.perf_counter() - start) * 1000.0
    except (asyncio.TimeoutError, TimeoutError, OSError):
        return None


def _build_dns_query(domain: str, tx_id: int) -> bytes:
    """Build a minimal RFC 1035 UDP DNS A-record query packet."""
    header = struct.pack("!HHHHHH", tx_id, 0x0100, 1, 0, 0, 0)
    labels = [part.encode("ascii") for part in domain.strip(".").split(".") if part]
    qname = b"".join(struct.pack("!B", len(label)) + label for label in labels) + b"\x00"
    question = struct.pack("!HH", 1, 1)  # QTYPE=A (1), QCLASS=IN (1)
    return header + qname + question


class _DnsDatagramProtocol(asyncio.DatagramProtocol):
    def __init__(self, tx_id: int, future: asyncio.Future[bytes]) -> None:
        self.tx_id = tx_id
        self.future = future

    def datagram_received(self, data: bytes, addr: tuple[str, int]) -> None:
        if len(data) >= 12 and not self.future.done():
            resp_id = struct.unpack("!H", data[:2])[0]
            if resp_id == self.tx_id:
                self.future.set_result(data)

    def error_received(self, exc: Exception) -> None:
        if not self.future.done():
            self.future.set_exception(exc)


async def _dns_query_rtt_ms(resolver_ip: str, domain: str, timeout_sec: float) -> float | None:
    """Send a minimal async UDP/53 DNS A-query and return RTT in ms, or None on failure."""
    loop = asyncio.get_running_loop()
    tx_id = random.randint(0, 0xFFFF)
    packet = _build_dns_query(domain, tx_id)
    future: asyncio.Future[bytes] = loop.create_future()
    transport: asyncio.DatagramTransport | None = None
    start = time.perf_counter()
    try:
        transport, _ = await asyncio.wait_for(
            loop.create_datagram_endpoint(
                lambda: _DnsDatagramProtocol(tx_id, future),
                remote_addr=(resolver_ip, 53),
            ),
            timeout=timeout_sec,
        )
        transport.sendto(packet)
        resp = await asyncio.wait_for(future, timeout=timeout_sec)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        if len(resp) < 12:
            return None
        flags = struct.unpack("!H", resp[2:4])[0]
        is_response = (flags & 0x8000) != 0
        rcode = flags & 0x000F
        if not is_response or rcode != 0:
            return None
        return elapsed_ms
    except (asyncio.TimeoutError, TimeoutError, OSError, ValueError):
        return None
    finally:
        if transport is not None:
            transport.close()


class NetworkCollector:
    """Asynchronous dual-layer network prober (ICMP with automatic TCP fallback)."""

    def __init__(
        self,
        public_targets: Sequence[str],
        gateway: str = "auto",
        packets_per_probe: int = 3,
        timeout_sec: float = 2.0,
        dns_targets: Sequence[str] | None = None,
        dns_query_domain: str = "example.com",
    ) -> None:
        self.public_targets = list(public_targets)
        self.gateway_setting = gateway
        self.packets_per_probe = packets_per_probe
        self.timeout_sec = timeout_sec
        self.dns_targets = list(dns_targets) if dns_targets is not None else []
        self.dns_query_domain = dns_query_domain
        self._icmp_blocked = False
        self._cached_gateway: str | None = None

    @property
    def using_tcp_fallback(self) -> bool:
        """Return True if unprivileged ICMP was rejected by the OS and TCP fallback is active."""
        return self._icmp_blocked

    def resolve_gateway(self) -> str | None:
        """Return configured gateway IP or auto-detect the current default gateway."""
        if self.gateway_setting.lower() != "auto":
            return self.gateway_setting
        detected = detect_default_gateway()
        if detected:
            self._cached_gateway = detected
        return detected or self._cached_gateway

    async def _probe_icmp(self, target: str, target_type: str) -> TargetProbeResult:
        """Probe a target using icmplib.async_ping(privileged=False)."""
        host = await async_ping(
            target,
            count=self.packets_per_probe,
            interval=0.15,
            timeout=self.timeout_sec,
            privileged=False,
        )
        rtts = [float(r) for r in host.rtts]
        # icmplib reports packet_loss as a fraction in [0.0, 1.0].
        loss_pct = max(0.0, min(100.0, float(host.packet_loss) * 100.0))
        reachable = bool(host.is_alive and rtts)
        avg_rtt = (sum(rtts) / len(rtts)) if rtts else None
        jitter = calculate_jitter(rtts)
        return TargetProbeResult(
            target=target,
            target_type=target_type,
            reachable=reachable,
            rtt_ms=round(avg_rtt, 3) if avg_rtt is not None else None,
            jitter_ms=round(jitter, 3) if jitter is not None else None,
            packet_loss_pct=round(loss_pct, 2),
            probe_method="icmp",
        )

    async def _probe_tcp(self, target: str, target_type: str) -> TargetProbeResult:
        """Fallback async TCP probe when unprivileged ICMP is blocked by the OS."""
        ports = (443, 80, 53) if target_type == "gateway" else (443,)
        rtts: list[float] = []
        chosen_port = ports[0]

        if len(ports) > 1:
            # Find a responsive port on the first packet, then reuse it.
            first_rtt: float | None = None
            for port in ports:
                rtt = await _tcp_connect_rtt_ms(target, port, self.timeout_sec)
                if rtt is not None:
                    first_rtt = rtt
                    chosen_port = port
                    break
            if first_rtt is not None:
                rtts.append(first_rtt)
            remaining = self.packets_per_probe - 1
        else:
            remaining = self.packets_per_probe

        for _ in range(remaining):
            rtt = await _tcp_connect_rtt_ms(target, chosen_port, self.timeout_sec)
            if rtt is not None:
                rtts.append(rtt)

        sent = self.packets_per_probe
        received = len(rtts)
        loss_pct = ((sent - received) / sent) * 100.0
        avg_rtt = (sum(rtts) / len(rtts)) if rtts else None
        jitter = calculate_jitter(rtts)
        return TargetProbeResult(
            target=target,
            target_type=target_type,
            reachable=received > 0,
            rtt_ms=round(avg_rtt, 3) if avg_rtt is not None else None,
            jitter_ms=round(jitter, 3) if jitter is not None else None,
            packet_loss_pct=round(loss_pct, 2),
            probe_method="tcp",
        )

    async def probe_target(self, target: str, target_type: str) -> TargetProbeResult:
        """Probe a single target using ICMP, falling back gracefully to TCP on permission errors."""
        if not self._icmp_blocked:
            try:
                return await self._probe_icmp(target, target_type)
            except (SocketPermissionError, PermissionError):
                self._icmp_blocked = True
            except ICMPLibError:
                return TargetProbeResult(
                    target=target,
                    target_type=target_type,
                    reachable=False,
                    rtt_ms=None,
                    jitter_ms=None,
                    packet_loss_pct=100.0,
                    probe_method="icmp",
                )

        return await self._probe_tcp(target, target_type)

    async def probe_dns(self, target: str) -> TargetProbeResult:
        """Probe a DNS resolver using a minimal async UDP/53 A-query."""
        rtt = await _dns_query_rtt_ms(target, self.dns_query_domain, self.timeout_sec)
        reachable = rtt is not None
        return TargetProbeResult(
            target=target,
            target_type="dns",
            reachable=reachable,
            rtt_ms=round(rtt, 3) if rtt is not None else None,
            jitter_ms=0.0 if reachable else None,
            packet_loss_pct=0.0 if reachable else 100.0,
            probe_method="dns",
        )

    async def probe_cycle(self) -> ProbeCycleResult:
        """Concurrently probe the local default gateway, public targets, and DNS resolvers."""
        timestamp_utc = datetime.now(timezone.utc).isoformat()
        gateway_ip = self.resolve_gateway()

        tasks = []
        if gateway_ip:
            tasks.append(self.probe_target(gateway_ip, "gateway"))
        for target in self.public_targets:
            tasks.append(self.probe_target(target, "public"))
        for dns_target in self.dns_targets:
            tasks.append(self.probe_dns(dns_target))

        results = await asyncio.gather(*tasks)
        gateway_result: TargetProbeResult | None = None
        public_results: list[TargetProbeResult] = []
        dns_results: list[TargetProbeResult] = []
        for res in results:
            if res.target_type == "gateway":
                gateway_result = res
            elif res.target_type == "dns":
                dns_results.append(res)
            else:
                public_results.append(res)

        return ProbeCycleResult(
            timestamp_utc=timestamp_utc,
            gateway_result=gateway_result,
            public_results=public_results,
            dns_results=dns_results,
        )
