"""Tests for StillUp live Ping and Traceroute diagnostics engine."""

from __future__ import annotations

import pytest

from stillup.diagnostics import (
    PingSample,
    parse_traceroute_line,
    summarize_ping,
    validate_target,
)


def test_validate_target_accepts_valid_and_rejects_unsafe() -> None:
    assert validate_target("1.1.1.1") == "1.1.1.1"
    assert validate_target(" 8.8.8.8 ") == "8.8.8.8"
    assert validate_target("2606:4700:4700::1111") == "2606:4700:4700::1111"
    assert validate_target("example.com") == "example.com"
    assert validate_target("dns.google") == "dns.google"

    for bad in ["", "   ", "-d", "--help", "1.1.1.1;whoami", "8.8.8.8 && dir", "host name"]:
        with pytest.raises(ValueError):
            validate_target(bad)


def test_parse_traceroute_line_cross_locale() -> None:
    # Windows English / standard
    hop1 = parse_traceroute_line("  1    <1 ms     5 ms    <1 ms  192.168.1.1 ")
    assert hop1 is not None
    assert hop1.hop == 1
    assert hop1.ip == "192.168.1.1"
    assert hop1.rtts_ms == [0.5, 5.0, 0.5]
    assert hop1.avg_rtt_ms == 2.0
    assert hop1.timed_out is False

    # Windows Turkish timeout
    hop_tr = parse_traceroute_line("  3     *        *        *     İstek zaman aşımına uğradı.")
    assert hop_tr is not None
    assert hop_tr.hop == 3
    assert hop_tr.ip is None
    assert hop_tr.timed_out is True
    assert hop_tr.rtts_ms == [None, None, None]

    # POSIX traceroute -n
    hop_posix = parse_traceroute_line(" 2  100.82.128.1  4.123 ms  3.987 ms  4.500 ms")
    assert hop_posix is not None
    assert hop_posix.hop == 2
    assert hop_posix.ip == "100.82.128.1"
    assert hop_posix.timed_out is False
    assert hop_posix.avg_rtt_ms is not None

    # Header/blank lines return None
    assert parse_traceroute_line("") is None
    assert parse_traceroute_line("Tracing route to 1.1.1.1 over a maximum of 20 hops") is None
    assert parse_traceroute_line("Trace complete.") is None


def test_summarize_ping_calculates_stats() -> None:
    samples = [
        PingSample(seq=1, target="1.1.1.1", reachable=True, rtt_ms=10.0, method="icmp", timestamp_utc="t1"),
        PingSample(seq=2, target="1.1.1.1", reachable=True, rtt_ms=20.0, method="icmp", timestamp_utc="t2"),
        PingSample(seq=3, target="1.1.1.1", reachable=False, rtt_ms=None, method="icmp", timestamp_utc="t3"),
        PingSample(seq=4, target="1.1.1.1", reachable=True, rtt_ms=15.0, method="icmp", timestamp_utc="t4"),
    ]
    summary = summarize_ping("1.1.1.1", samples)
    assert summary.sent == 4
    assert summary.received == 3
    assert summary.loss_pct == 25.0
    assert summary.min_ms == 10.0
    assert summary.avg_ms == 15.0
    assert summary.max_ms == 20.0
    assert summary.jitter_ms == 7.5


def test_gateway_auto_resolves_dynamically(monkeypatch) -> None:
    from stillup import collector as collector_mod

    monkeypatch.setattr(collector_mod, "detect_default_gateway", lambda: "10.0.0.1")
    col = collector_mod.NetworkCollector(public_targets=["1.1.1.1"], gateway="auto")
    assert col.resolve_gateway() == "10.0.0.1"

    # When detection temporarily returns None, cached gateway is used
    monkeypatch.setattr(collector_mod, "detect_default_gateway", lambda: None)
    assert col.resolve_gateway() == "10.0.0.1"


def test_iter_mtr_aggregates_hop_stats(monkeypatch) -> None:
    from stillup import diagnostics

    def _fake_traceroute(target: str, max_hops: int = 20, timeout_sec: float = 2.0, resolve_dns: bool = False, cancel_event=None):
        yield diagnostics.TracerouteHop(hop=1, ip="192.168.1.1", rtts_ms=[1.0, 1.0, 1.0], avg_rtt_ms=1.0, timed_out=False, raw_line="1")
        yield diagnostics.TracerouteHop(hop=2, ip=None, rtts_ms=[None, None, None], avg_rtt_ms=None, timed_out=True, raw_line="2")
        yield diagnostics.TracerouteHop(hop=3, ip=target, rtts_ms=[12.0, 14.0, 13.0], avg_rtt_ms=13.0, timed_out=False, raw_line="3")

    async def _fake_probe(target: str, timeout_sec: float, use_tcp: list[bool]) -> float | None:
        return 2.0 if target == "192.168.1.1" else 15.0

    monkeypatch.setattr(diagnostics, "iter_traceroute", _fake_traceroute)
    monkeypatch.setattr(diagnostics, "_probe_once_async", _fake_probe)

    cycles = list(diagnostics.iter_mtr("1.1.1.1", cycles=3, max_hops=10, timeout_sec=1.0))
    assert len(cycles) == 3
    assert cycles[-1]["cycle"] == 3
    assert cycles[-1]["total_cycles"] == 3
    hops = cycles[-1]["hops"]
    assert len(hops) == 3
    assert hops[0]["ip"] == "192.168.1.1"
    assert hops[0]["sent"] == 3
    assert hops[0]["received"] == 3
    assert hops[0]["loss_pct"] == 0.0
    assert hops[0]["best_ms"] == 1.0
    assert hops[0]["worst_ms"] == 2.0
    assert hops[1]["loss_pct"] == 100.0
    assert hops[2]["avg_ms"] == 14.33


def test_run_bufferbloat_test_online_and_offline_fallback(monkeypatch) -> None:
    from stillup import diagnostics

    state = {"loaded": False}

    async def _fake_probe(target: str, timeout_sec: float, use_tcp: list[bool]) -> float | None:
        return 25.0 if state["loaded"] else 10.0

    import time

    class _FakeResp:
        def __init__(self, is_post: bool = False) -> None:
            self.status = 200
            self.will_close = False
            self._remaining = 0 if is_post else 200_000

        def readinto(self, buf: bytearray) -> int:
            if self._remaining <= 0:
                return 0
            time.sleep(0.002)
            n = min(len(buf), self._remaining)
            buf[:n] = b"x" * n
            self._remaining -= n
            return n

        def read(self, size: int = -1) -> bytes:
            return b""

    class _FakeConn:
        def __init__(self) -> None:
            self.sock = None
            self._is_post = False

        def request(self, method: str, path: str, headers=None) -> None:
            state["loaded"] = True
            self._is_post = method == "POST"

        def putrequest(self, method: str, path: str, skip_host: bool = False) -> None:
            state["loaded"] = True
            self._is_post = method == "POST"

        def putheader(self, key: str, value: str) -> None:
            pass

        def endheaders(self) -> None:
            pass

        def send(self, data) -> None:
            time.sleep(0.002)
            state["loaded"] = True

        def getresponse(self) -> _FakeResp:
            return _FakeResp(is_post=self._is_post)

        def close(self) -> None:
            pass

    def _fake_open_conn(host, port, timeout, ssl_context, rcvbuf=None, sndbuf=None):
        return _FakeConn()

    monkeypatch.setattr(diagnostics, "_probe_once_async", _fake_probe)
    monkeypatch.setattr(diagnostics, "_open_https_connection", _fake_open_conn)
    diagnostics._ENDPOINT_COOLDOWNS.clear()

    events = list(diagnostics.run_bufferbloat_test("1.1.1.1", duration_sec=0.4, idle_sec=0.3, dl_streams=2, ul_streams=2))
    assert any(e["event"] == "sample" for e in events)
    done = events[-1]
    assert done["event"] == "done"
    assert done["idle_rtt_ms"] == 10.0
    assert done["idle_median_ms"] == 10.0
    assert done["idle_p95_ms"] == 10.0
    assert done["idle_min_ms"] == 10.0
    assert done["idle_max_ms"] == 10.0
    assert done["loaded_rtt_ms"] == 25.0
    assert done["delta_ms"] == 15.0
    assert done["grade"] == "A"
    assert done["dl_grade"] == "A"
    assert done["ul_grade"] == "A"
    assert done["bloat_direction"] == "none"
    assert done["dl_server"] == "CacheFly CDN"
    assert done["ul_server"] == "Cloudflare Speed"
    assert done["download_mbps"] is not None and done["download_mbps"] > 0
    assert done["upload_mbps"] is not None and done["upload_mbps"] > 0
    assert done["dl_loaded_rtt_ms"] == 25.0
    assert done["dl_median_ms"] == 25.0
    assert done["dl_p95_ms"] == 25.0
    assert done["dl_min_ms"] == 25.0
    assert done["dl_max_ms"] == 25.0
    assert done["ul_loaded_rtt_ms"] == 25.0
    assert done["ul_median_ms"] == 25.0
    assert done["ul_p95_ms"] == 25.0
    assert done["ul_min_ms"] == 25.0
    assert done["ul_max_ms"] == 25.0
    assert done["dl_delta_ms"] == 15.0
    assert done["ul_delta_ms"] == 15.0
    assert set(done["capabilities"].keys()) == {
        "web_browsing",
        "video_calls",
        "video_streaming",
        "low_latency_gaming",
    }
    assert done["offline_note"] is None

    # Offline fallback
    state["loaded"] = False

    def _fail_open_conn(host, port, timeout, ssl_context, rcvbuf=None, sndbuf=None):
        raise OSError("network unreachable")

    monkeypatch.setattr(diagnostics, "_open_https_connection", _fail_open_conn)
    offline_events = list(diagnostics.run_bufferbloat_test("1.1.1.1", duration_sec=0.3, idle_sec=0.2, dl_streams=1, ul_streams=1))
    offline_done = offline_events[-1]
    assert offline_done["event"] == "done"
    assert offline_done["idle_rtt_ms"] == 10.0
    assert offline_done["download_mbps"] is None
    assert offline_done["upload_mbps"] is None
    assert offline_done["grade"] == "N/A"
    assert offline_done["offline_note"] is not None


def test_run_bufferbloat_transient_error_recovery(monkeypatch) -> None:
    import threading
    from stillup import diagnostics

    async def _fake_probe(target: str, timeout_sec: float, use_tcp: list[bool]) -> float | None:
        return 12.0

    attempts = {"count": 0}
    lock = threading.Lock()

    class _RecoveringResp:
        def __init__(self, is_post: bool = False) -> None:
            self.status = 200
            self.will_close = False
            self._remaining = 0 if is_post else 150_000

        def readinto(self, buf: bytearray) -> int:
            if self._remaining <= 0:
                return 0
            n = min(len(buf), self._remaining)
            buf[:n] = b"x" * n
            self._remaining -= n
            return n

        def read(self, size: int = -1) -> bytes:
            return b""

    class _RecoveringConn:
        def __init__(self) -> None:
            self.sock = None
            self._is_post = False

        def request(self, method: str, path: str, headers=None) -> None:
            self._is_post = method == "POST"

        def putrequest(self, method: str, path: str, skip_host: bool = False) -> None:
            self._is_post = method == "POST"

        def putheader(self, key: str, value: str) -> None:
            pass

        def endheaders(self) -> None:
            pass

        def send(self, data) -> None:
            pass

        def getresponse(self) -> _RecoveringResp:
            return _RecoveringResp(is_post=self._is_post)

        def close(self) -> None:
            pass

    def _flaky_open_conn(host, port, timeout, ssl_context, rcvbuf=None, sndbuf=None):
        with lock:
            attempts["count"] += 1
            cur = attempts["count"]
        if cur <= 2:
            raise TimeoutError("transient connect timeout")
        return _RecoveringConn()

    monkeypatch.setattr(diagnostics, "_probe_once_async", _fake_probe)
    monkeypatch.setattr(diagnostics, "_open_https_connection", _flaky_open_conn)

    events = list(diagnostics.run_bufferbloat_test("1.1.1.1", duration_sec=0.5, idle_sec=0.2, dl_streams=2, ul_streams=2))
    done = events[-1]
    assert done["event"] == "done"
    assert done["download_mbps"] is not None and done["download_mbps"] > 0
    assert done["upload_mbps"] is not None and done["upload_mbps"] > 0


def test_run_bufferbloat_cancel_unblocks_stalled_socket(monkeypatch) -> None:
    import threading
    import time
    from stillup import diagnostics

    async def _fake_probe(target: str, timeout_sec: float, use_tcp: list[bool]) -> float | None:
        return 11.0

    cancel_ev = threading.Event()
    stalled_entered = threading.Event()

    class _StalledResp:
        def __init__(self, unblocked: threading.Event) -> None:
            self.status = 200
            self.will_close = False
            self._unblocked = unblocked

        def readinto(self, buf: bytearray) -> int:
            stalled_entered.set()
            self._unblocked.wait(timeout=10.0)
            raise OSError("socket closed")

    class _StalledConn:
        def __init__(self) -> None:
            self.sock = None
            self._unblocked = threading.Event()

        def request(self, method: str, path: str, headers=None) -> None:
            pass

        def getresponse(self) -> _StalledResp:
            return _StalledResp(self._unblocked)

        def close(self) -> None:
            self._unblocked.set()

    def _stalled_open_conn(host, port, timeout, ssl_context, rcvbuf=None, sndbuf=None):
        return _StalledConn()

    monkeypatch.setattr(diagnostics, "_probe_once_async", _fake_probe)
    monkeypatch.setattr(diagnostics, "_open_https_connection", _stalled_open_conn)

    def _trigger_cancel() -> None:
        stalled_entered.wait(timeout=2.0)
        cancel_ev.set()

    canceller = threading.Thread(target=_trigger_cancel, daemon=True)
    canceller.start()

    t0 = time.perf_counter()
    events = list(diagnostics.run_bufferbloat_test("1.1.1.1", cancel_event=cancel_ev, duration_sec=5.0, idle_sec=0.2, dl_streams=2, ul_streams=1))
    elapsed = time.perf_counter() - t0
    canceller.join(timeout=1.0)

    assert elapsed < 1.5
    assert all(e["event"] != "done" for e in events)


def test_bufferbloat_grade_waveform_thresholds() -> None:
    from stillup import diagnostics

    assert diagnostics._bufferbloat_grade(None) == "N/A"
    assert diagnostics._bufferbloat_grade(0.0) == "A+"
    assert diagnostics._bufferbloat_grade(4.99) == "A+"
    assert diagnostics._bufferbloat_grade(5.0) == "A"
    assert diagnostics._bufferbloat_grade(29.99) == "A"
    assert diagnostics._bufferbloat_grade(30.0) == "B"
    assert diagnostics._bufferbloat_grade(59.99) == "B"
    assert diagnostics._bufferbloat_grade(60.0) == "C"
    assert diagnostics._bufferbloat_grade(199.99) == "C"
    assert diagnostics._bufferbloat_grade(200.0) == "D"
    assert diagnostics._bufferbloat_grade(399.99) == "D"
    assert diagnostics._bufferbloat_grade(400.0) == "F"


def test_run_bufferbloat_429_cooldown_and_mirror_failover(monkeypatch) -> None:
    import time
    from stillup import diagnostics

    diagnostics._ENDPOINT_COOLDOWNS.clear()
    seen_hosts: list[str] = []

    async def _fake_probe(target: str, timeout_sec: float, use_tcp: list[bool]) -> float | None:
        return 14.0

    class _FailoverResp:
        def __init__(self, status: int, is_post: bool = False, retry_after: str | None = None) -> None:
            self.status = status
            self.will_close = False
            self._remaining = 0 if is_post else 150_000
            self.headers = {"Retry-After": retry_after} if retry_after is not None else {}

        def getheader(self, name: str, default=None):
            return self.headers.get(name, default)

        def readinto(self, buf: bytearray) -> int:
            if self._remaining <= 0:
                return 0
            time.sleep(0.002)
            n = min(len(buf), self._remaining)
            buf[:n] = b"x" * n
            self._remaining -= n
            return n

        def read(self, size: int = -1) -> bytes:
            return b""

    class _FailoverConn:
        def __init__(self, host: str) -> None:
            self.sock = None
            self._host = host
            self._is_post = False

        def request(self, method: str, path: str, headers=None) -> None:
            self._is_post = method == "POST"

        def putrequest(self, method: str, path: str, skip_host: bool = False) -> None:
            self._is_post = method == "POST"

        def putheader(self, key: str, value: str) -> None:
            pass

        def endheaders(self) -> None:
            pass

        def send(self, data) -> None:
            time.sleep(0.001)

        def getresponse(self) -> _FailoverResp:
            if self._host == "cachefly.cachefly.net":
                return _FailoverResp(429, is_post=False, retry_after="120")
            if self._host == "speed.cloudflare.com" and self._is_post:
                return _FailoverResp(429, is_post=True)
            return _FailoverResp(200, is_post=self._is_post)

        def close(self) -> None:
            pass

    def _open_conn(host, port, timeout, ssl_context, rcvbuf=None, sndbuf=None):
        seen_hosts.append(host)
        return _FailoverConn(host)

    monkeypatch.setattr(diagnostics, "_probe_once_async", _fake_probe)
    monkeypatch.setattr(diagnostics, "_open_https_connection", _open_conn)

    try:
        # Run 1: hits 429 on CacheFly DL and Cloudflare UL, fails over immediately to OVH Proof + HTTPBin EU
        run1 = list(diagnostics.run_bufferbloat_test("1.1.1.1", duration_sec=0.4, idle_sec=0.2, dl_streams=2, ul_streams=2))
        done1 = run1[-1]
        assert done1["event"] == "done"
        assert done1["download_mbps"] is not None and done1["download_mbps"] > 0
        assert done1["upload_mbps"] is not None and done1["upload_mbps"] > 0
        assert done1["dl_server"] == "OVH Proof"
        assert done1["ul_server"] == "HTTPBin EU"
        assert done1["offline_note"] is None
        assert diagnostics._is_endpoint_cooled_down("cachefly.cachefly.net")
        assert diagnostics._is_endpoint_cooled_down("speed.cloudflare.com")

        # Run 2: skips cooled-down hosts completely without even attempting them
        seen_hosts.clear()
        run2 = list(diagnostics.run_bufferbloat_test("1.1.1.1", duration_sec=0.4, idle_sec=0.2, dl_streams=2, ul_streams=2))
        done2 = run2[-1]
        assert done2["event"] == "done"
        assert "cachefly.cachefly.net" not in seen_hosts
        assert "speed.cloudflare.com" not in seen_hosts
        assert done2["download_mbps"] is not None and done2["download_mbps"] > 0
        assert done2["upload_mbps"] is not None and done2["upload_mbps"] > 0
        assert done2["dl_server"] == "OVH Proof"
        assert done2["ul_server"] == "HTTPBin EU"
    finally:
        diagnostics._ENDPOINT_COOLDOWNS.clear()


def test_compute_capabilities_and_bloat_direction() -> None:
    from stillup import diagnostics

    caps_good = diagnostics._compute_capabilities("A+", 25.0, 100.0, 20.0)
    assert caps_good == {
        "web_browsing": "good",
        "video_calls": "good",
        "video_streaming": "good",
        "low_latency_gaming": "good",
    }

    caps_warn = diagnostics._compute_capabilities("C", 95.0, 10.0, 2.0)
    assert caps_warn["low_latency_gaming"] == "warn"
    assert caps_warn["video_calls"] == "warn"
    assert caps_warn["video_streaming"] == "warn"
    assert caps_warn["web_browsing"] == "good"

    caps_poor = diagnostics._compute_capabilities("F", 500.0, 0.5, 0.2)
    assert caps_poor == {
        "web_browsing": "poor",
        "video_calls": "poor",
        "video_streaming": "poor",
        "low_latency_gaming": "poor",
    }


def test_resolve_target_ip_prefers_ipv4_with_ipv6_fallback(monkeypatch) -> None:
    import socket
    from stillup import diagnostics

    assert diagnostics._resolve_target_ip("1.1.1.1") == "1.1.1.1"
    assert diagnostics._resolve_target_ip("2606:4700:4700::1111") == "2606:4700:4700::1111"

    def _fake_getaddrinfo(host, port, family=0, type=0):
        if family == socket.AF_INET:
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 0))]
        return [(socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2606:2800:220:1:248:1893:25c8:1946", 0, 0, 0))]

    monkeypatch.setattr(socket, "getaddrinfo", _fake_getaddrinfo)
    assert diagnostics._resolve_target_ip("example.com") == "93.184.216.34"

    def _fake_ipv6_only(host, port, family=0, type=0):
        if family == socket.AF_INET:
            raise socket.gaierror("no v4")
        if family == socket.AF_INET6:
            return [(socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2606:4700:4700::1111", 0, 0, 0))]
        raise socket.gaierror("no addr")

    monkeypatch.setattr(socket, "getaddrinfo", _fake_ipv6_only)
    assert diagnostics._resolve_target_ip("v6only.example") == "2606:4700:4700::1111"

    def _fake_fail(host, port, family=0, type=0):
        raise socket.gaierror("not found")

    monkeypatch.setattr(socket, "getaddrinfo", _fake_fail)
    assert diagnostics._resolve_target_ip("missing.invalid") is None


def test_classify_hop_zone() -> None:
    from stillup.diagnostics import classify_hop_zone

    assert classify_hop_zone(None, "1.1.1.1") == "timeout"
    assert classify_hop_zone("1.1.1.1", "1.1.1.1") == "target"
    assert classify_hop_zone("100.64.0.1", "1.1.1.1") == "cgnat"
    assert classify_hop_zone("100.127.255.254", "1.1.1.1") == "cgnat"
    assert classify_hop_zone("192.168.1.1", "1.1.1.1") == "lan"
    assert classify_hop_zone("10.0.0.1", "1.1.1.1") == "lan"
    assert classify_hop_zone("127.0.0.1", "1.1.1.1") == "lan"
    assert classify_hop_zone("169.254.1.1", "1.1.1.1") == "lan"
    assert classify_hop_zone("8.8.8.8", "1.1.1.1") == "wan"


def test_analyze_hop_losses_ratelimit_and_root_cause() -> None:
    from stillup.diagnostics import analyze_hop_losses

    hops = [
        {"hop": 1, "ip": "192.168.1.1", "loss_pct": 0.0},
        {"hop": 2, "ip": "100.64.1.1", "loss_pct": 40.0},  # ICMP rate-limit (downstream min = 0.0 < 5.0)
        {"hop": 3, "ip": None, "loss_pct": 100.0},         # no_reply
        {"hop": 4, "ip": "9.9.9.9", "loss_pct": 0.0},
    ]
    analyze_hop_losses(hops)

    assert hops[0]["loss_kind"] == "none"
    assert hops[0]["is_root_cause"] is False

    assert hops[1]["loss_kind"] == "icmp_ratelimit"
    assert hops[1]["is_root_cause"] is False

    assert hops[2]["loss_kind"] == "no_reply"
    assert hops[2]["is_root_cause"] is False

    assert hops[3]["loss_kind"] == "none"
    assert hops[3]["is_root_cause"] is False

    hops2 = [
        {"hop": 1, "ip": "192.168.1.1", "loss_pct": 0.0},
        {"hop": 2, "ip": "9.9.9.9", "loss_pct": 12.0},     # first real_loss -> root cause
        {"hop": 3, "ip": "1.1.1.1", "loss_pct": 12.0},     # downstream real_loss -> not root cause
    ]
    analyze_hop_losses(hops2)
    assert hops2[1]["loss_kind"] == "real_loss"
    assert hops2[1]["is_root_cause"] is True
    assert hops2[2]["loss_kind"] == "real_loss"
    assert hops2[2]["is_root_cause"] is False


def test_iter_traceroute_subprocess_max_hops_zero_and_stop_after_timeouts(monkeypatch) -> None:
    import subprocess
    from stillup import diagnostics

    captured_cmd: list[str] = []

    class _FakeProc:
        def __init__(self) -> None:
            self.stdout = iter(
                [
                    "  1     1 ms     1 ms     1 ms  192.168.1.1\n",
                    "  2     *        *        *     Request timed out.\n",
                    "  3    10 ms    11 ms    10 ms  10.0.0.1\n",
                    "  4     *        *        *     Request timed out.\n",
                    "  5     *        *        *     Request timed out.\n",
                    "  6     *        *        *     Request timed out.\n",
                    "  7    20 ms    20 ms    20 ms  1.1.1.1\n",
                ]
            )
            self._terminated = False

        def poll(self):
            return 0 if self._terminated else None

        def terminate(self) -> None:
            self._terminated = True

        def wait(self, timeout=None) -> int:
            return 0

    def _fake_popen(cmd, **kwargs):
        captured_cmd.extend(cmd)
        return _FakeProc()

    monkeypatch.setattr(subprocess, "Popen", _fake_popen)

    hops = list(
        diagnostics.iter_traceroute(
            "1.1.1.1",
            max_hops=0,
            timeout_sec=1.0,
            stop_after_timeouts=3,
            use_fast_windows=False,
        )
    )
    assert "255" in captured_cmd
    # Hop 1, intermediate timeout hop 2, and hop 3 are yielded; trailing 4, 5, 6 are trimmed.
    assert [h.hop for h in hops] == [1, 2, 3]
    assert hops[1].timed_out is True


def test_discover_hops_windows_icmp_loopback_and_fallback(monkeypatch) -> None:
    import platform
    from stillup import diagnostics

    if platform.system().lower() == "windows":
        hops = diagnostics._discover_hops_windows_icmp("127.0.0.1", max_hops=0, timeout_sec=1.0)
        assert hops is not None
        assert len(hops) == 1
        assert hops[0].hop == 1
        assert hops[0].ip == "127.0.0.1"
        assert hops[0].timed_out is False

    # Verify clean fallback (returns None) when ctypes raises
    monkeypatch.setattr(diagnostics.ctypes, "windll", object(), raising=False)
    assert diagnostics._discover_hops_windows_icmp("127.0.0.1", max_hops=5) is None


def test_iter_mtr_continuous_cycles_zero(monkeypatch) -> None:
    import threading
    from stillup import diagnostics

    def _fake_traceroute(target: str, max_hops: int = 0, timeout_sec: float = 2.0, resolve_dns: bool = False, cancel_event=None, stop_after_timeouts: int = 5):
        yield diagnostics.TracerouteHop(hop=1, ip="192.168.1.1", rtts_ms=[1.0], avg_rtt_ms=1.0, timed_out=False, raw_line="1")

    async def _fake_probe(target: str, timeout_sec: float, use_tcp: list[bool]) -> float | None:
        return 2.0

    monkeypatch.setattr(diagnostics, "iter_traceroute", _fake_traceroute)
    monkeypatch.setattr(diagnostics, "_probe_once_async", _fake_probe)

    cancel_ev = threading.Event()
    out = []
    for item in diagnostics.iter_mtr("1.1.1.1", cycles=0, max_hops=0, timeout_sec=1.0, cancel_event=cancel_ev):
        out.append(item)
        if item["cycle"] >= 3:
            cancel_ev.set()

    assert [c["cycle"] for c in out] == [1, 2, 3]
    assert all(c["total_cycles"] == 0 for c in out)


def test_rdns_cache_and_schedule(monkeypatch) -> None:
    import socket
    import time
    from stillup import diagnostics

    diagnostics._RDNS_CACHE.clear()
    diagnostics._RDNS_PENDING.clear()

    def _fake_gethostbyaddr(ip: str):
        return ("one.one.one.one", [], [ip])

    monkeypatch.setattr(socket, "gethostbyaddr", _fake_gethostbyaddr)
    assert diagnostics.resolve_hostname_cached("1.1.1.1") is None
    diagnostics.schedule_rdns_lookup("1.1.1.1")

    deadline = time.perf_counter() + 2.0
    while time.perf_counter() < deadline:
        val = diagnostics.resolve_hostname_cached("1.1.1.1")
        if val is not None:
            break
        time.sleep(0.01)

    assert diagnostics.resolve_hostname_cached("1.1.1.1") == "one.one.one.one"


def test_lookup_ip_rdap_local_and_public(monkeypatch) -> None:
    import io
    import json
    import urllib.request
    from stillup import diagnostics

    diagnostics._RDAP_CACHE.clear()

    def _fail_urlopen(*args, **kwargs):
        raise AssertionError("urlopen must not be called for local/CGNAT IPs")

    monkeypatch.setattr(urllib.request, "urlopen", _fail_urlopen)

    lan = diagnostics.lookup_ip_rdap("192.168.1.1")
    assert lan["source"] == "local"
    assert lan["asn"] is None

    cgnat = diagnostics.lookup_ip_rdap("100.64.1.10")
    assert cgnat["source"] == "local"
    assert cgnat["cidr"] == "100.64.0.0/10"

    loop = diagnostics.lookup_ip_rdap("127.0.0.1")
    assert loop["source"] == "local"

    ll = diagnostics.lookup_ip_rdap("169.254.10.1")
    assert ll["source"] == "local"

    sample_rdap = {
        "name": "APNIC-LABS",
        "country": "AU",
        "cidr0_cidrs": [{"v4prefix": "1.1.1.0", "length": 24}],
        "arin_originas0_originautnums": [13335],
        "entities": [
            {
                "roles": ["registrant"],
                "vcardArray": ["vcard", [["fn", {}, "text", "Cloudflare, Inc."]]],
            }
        ],
    }

    class _FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(
        urllib.request,
        "urlopen",
        lambda req, timeout=5.0: _FakeResp(json.dumps(sample_rdap).encode("utf-8")),
    )

    pub = diagnostics.lookup_ip_rdap("1.1.1.1")
    assert pub["ip"] == "1.1.1.1"
    assert pub["org"] == "Cloudflare, Inc."
    assert pub["name"] == "APNIC-LABS"
    assert pub["country"] == "AU"
    assert pub["cidr"] == "1.1.1.0/24"
    assert pub["asn"] == "AS13335"
    assert pub["source"] == "rdap.org"


def test_route_plot_session_lifecycle_controls_and_export(monkeypatch) -> None:
    from stillup import diagnostics

    discover_calls = {"count": 0}

    def _fake_traceroute(target: str, max_hops: int = 0, timeout_sec: float = 2.0, resolve_dns: bool = False, cancel_event=None, stop_after_timeouts: int = 5):
        discover_calls["count"] += 1
        hop2_ip = "100.64.0.1" if discover_calls["count"] == 1 else "100.64.0.2"
        yield diagnostics.TracerouteHop(hop=1, ip="192.168.1.1", rtts_ms=[1.0], avg_rtt_ms=1.0, timed_out=False, raw_line="1")
        yield diagnostics.TracerouteHop(hop=2, ip=hop2_ip, rtts_ms=[5.0], avg_rtt_ms=5.0, timed_out=False, raw_line="2")
        yield diagnostics.TracerouteHop(hop=3, ip="1.1.1.1", rtts_ms=[12.0], avg_rtt_ms=12.0, timed_out=False, raw_line="3")

    async def _fake_probe(target: str, timeout_sec: float, use_tcp: list[bool]) -> float | None:
        return {"192.168.1.1": 1.2, "100.64.0.1": 5.4, "100.64.0.2": 6.1, "1.1.1.1": 12.5}.get(target)

    monkeypatch.setattr(diagnostics, "iter_traceroute", _fake_traceroute)
    monkeypatch.setattr(diagnostics, "_probe_once_async", _fake_probe)

    session = diagnostics.RoutePlotSession(
        target="1.1.1.1",
        interval_sec=0.5,
        max_hops=0,
        stop_after_timeouts=5,
        timeout_sec=1.0,
        resolve_dns=False,
        rediscover_every=2,
        session_id="test-rp-1",
    )

    seen_events: list[tuple[str, dict]] = []
    sample_count = 0
    for ev_name, payload in session.run_events():
        seen_events.append((ev_name, payload))
        if ev_name == "sample":
            sample_count += 1
            assert "hops" in payload and "sample_rtts" in payload
            assert len(payload["sample_rtts"]) == 3
            if sample_count == 1:
                session.add_annotation("Spike observed", hop=3)
                session.set_interval(0.5)
            elif sample_count >= 3:
                session.stop()

    names = [n for n, _ in seen_events]
    assert names[0] == "start"
    assert "discovering" in names
    assert "route_ready" in names
    assert "sample" in names
    assert "annotation" in names
    assert "route_change" in names
    assert names[-1] == "done"

    snap = session.get_snapshot()
    assert snap["session_id"] == "test-rp-1"
    assert snap["cycle"] >= 3
    assert len(snap["annotations"]) == 1
    assert len(snap["route_changes"]) >= 1

    csv_text = session.export_csv()
    lines = [line for line in csv_text.strip().splitlines() if line]
    assert lines[0].startswith("timestamp_utc,cycle,hop,ip,hostname,zone,rtt_ms")
    assert len(lines) > 1
