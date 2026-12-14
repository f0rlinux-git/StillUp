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

    class _FakeResp:
        def __init__(self) -> None:
            self._chunks = [b"x" * 100000, b""]

        def read(self, _size: int = -1) -> bytes:
            return self._chunks.pop(0) if self._chunks else b""

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    def _fake_urlopen(req, timeout=8.0):
        state["loaded"] = True
        if getattr(req, "method", None) == "POST" and req.data is not None:
            while req.data.read(65536):
                pass
            return _FakeResp()
        return _FakeResp()

    monkeypatch.setattr(diagnostics, "_probe_once_async", _fake_probe)
    monkeypatch.setattr(diagnostics.urllib.request, "urlopen", _fake_urlopen)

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

    def _fail_urlopen(req, timeout=8.0):
        raise OSError("network unreachable")

    monkeypatch.setattr(diagnostics.urllib.request, "urlopen", _fail_urlopen)
    offline_events = list(diagnostics.run_bufferbloat_test("1.1.1.1", duration_sec=0.3, idle_sec=0.2, dl_streams=1, ul_streams=1))
    offline_done = offline_events[-1]
    assert offline_done["event"] == "done"
    assert offline_done["idle_rtt_ms"] == 10.0
    assert offline_done["download_mbps"] is None
    assert offline_done["upload_mbps"] is None
    assert offline_done["grade"] == "N/A"
    assert offline_done["offline_note"] is not None
