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

    events = list(diagnostics.run_bufferbloat_test("1.1.1.1", duration_sec=0.4, idle_sec=0.3, dl_streams=2, ul_streams=2))
    assert any(e["event"] == "sample" for e in events)
    done = events[-1]
    assert done["event"] == "done"
    assert done["idle_rtt_ms"] == 10.0
    assert done["loaded_rtt_ms"] == 25.0
    assert done["delta_ms"] == 15.0
    assert done["grade"] == "B"
    assert done["dl_grade"] == "B"
    assert done["ul_grade"] == "B"
    assert done["download_mbps"] is not None and done["download_mbps"] > 0
    assert done["upload_mbps"] is not None and done["upload_mbps"] > 0
    assert done["dl_loaded_rtt_ms"] == 25.0
    assert done["ul_loaded_rtt_ms"] == 25.0
    assert done["dl_delta_ms"] == 15.0
    assert done["ul_delta_ms"] == 15.0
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
