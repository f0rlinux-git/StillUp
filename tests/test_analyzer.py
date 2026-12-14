"""Unit tests for jitter calculation, dual-layer classification, and incident state machine."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from stillup.analyzer import ConnectionAnalyzer, CycleClassification, classify_cycle
from stillup.collector import ProbeCycleResult, TargetProbeResult, calculate_jitter
from stillup.config import ThresholdsConfig
from stillup.storage import Storage


def _make_cycle(
    ts: datetime,
    gw_ok: bool = True,
    pub_rtts: tuple[float | None, float | None] = (20.0, 22.0),
    pub_losses: tuple[float, float] = (0.0, 0.0),
    include_gateway: bool = True,
) -> ProbeCycleResult:
    gw = (
        TargetProbeResult(
            target="192.168.1.1",
            target_type="gateway",
            reachable=gw_ok,
            rtt_ms=1.8 if gw_ok else None,
            jitter_ms=0.3 if gw_ok else None,
            packet_loss_pct=0.0 if gw_ok else 100.0,
            probe_method="icmp",
        )
        if include_gateway
        else None
    )
    public = []
    for target, rtt, loss in zip(("1.1.1.1", "8.8.8.8"), pub_rtts, pub_losses):
        reachable = rtt is not None and loss < 100.0
        public.append(
            TargetProbeResult(
                target=target,
                target_type="public",
                reachable=reachable,
                rtt_ms=rtt if reachable else None,
                jitter_ms=1.0 if reachable else None,
                packet_loss_pct=loss,
                probe_method="icmp",
            )
        )
    return ProbeCycleResult(
        timestamp_utc=ts.isoformat(),
        gateway_result=gw,
        public_results=public,
    )


def test_calculate_jitter() -> None:
    assert calculate_jitter([]) is None
    assert calculate_jitter([15.0]) == 0.0
    assert calculate_jitter([20.0, 20.0, 20.0]) == 0.0
    # |24 - 20| = 4, |18 - 24| = 6 -> mean = 5.0
    assert calculate_jitter([20.0, 24.0, 18.0]) == 5.0


def test_dual_layer_classification() -> None:
    thresh = ThresholdsConfig(high_latency_ms=100.0, packet_loss_pct=5.0)
    t0 = datetime(2026, 12, 14, 12, 0, 0, tzinfo=timezone.utc)

    assert classify_cycle(_make_cycle(t0, gw_ok=True, pub_rtts=(18.0, 21.0)), thresh).classification == CycleClassification.OK
    assert (
        classify_cycle(
            _make_cycle(t0, gw_ok=True, pub_rtts=(None, None), pub_losses=(100.0, 100.0)),
            thresh,
        ).classification
        == CycleClassification.ISP_OUTAGE
    )
    assert (
        classify_cycle(
            _make_cycle(t0, gw_ok=False, pub_rtts=(None, None), pub_losses=(100.0, 100.0)),
            thresh,
        ).classification
        == CycleClassification.LOCAL_OUTAGE
    )
    assert (
        classify_cycle(
            _make_cycle(t0, gw_ok=True, pub_rtts=(135.0, 145.0), pub_losses=(0.0, 0.0)),
            thresh,
        ).classification
        == CycleClassification.DEGRADED
    )
    assert (
        classify_cycle(
            _make_cycle(t0, gw_ok=True, pub_rtts=(22.0, None), pub_losses=(0.0, 100.0)),
            thresh,
        ).classification
        == CycleClassification.DEGRADED
    )


def test_incident_open_close_and_blip_filtering() -> None:
    storage = Storage(":memory:")
    try:
        thresh = ThresholdsConfig(
            high_latency_ms=100.0,
            packet_loss_pct=5.0,
            outage_consecutive_failures=3,
            recovery_consecutive_successes=2,
        )
        analyzer = ConnectionAnalyzer(storage=storage, thresholds=thresh)
        t0 = datetime(2026, 12, 14, 14, 0, 0, tzinfo=timezone.utc)

        # Two isolated failures (< 3) should NOT open an incident
        analyzer.process_cycle(_make_cycle(t0, gw_ok=True, pub_rtts=(None, None), pub_losses=(100.0, 100.0)))
        analyzer.process_cycle(_make_cycle(t0 + timedelta(seconds=5), gw_ok=True, pub_rtts=(None, None), pub_losses=(100.0, 100.0)))
        analyzer.process_cycle(_make_cycle(t0 + timedelta(seconds=10), gw_ok=True, pub_rtts=(20.0, 21.0)))
        assert storage.get_incidents() == []

        # Three consecutive ISP outage failures SHOULD open an incident starting at t0 + 20s
        for step in (20, 25, 30, 35):
            analyzer.process_cycle(
                _make_cycle(
                    t0 + timedelta(seconds=step),
                    gw_ok=True,
                    pub_rtts=(None, None),
                    pub_losses=(100.0, 100.0),
                )
            )
        assert analyzer.active_incident_id is not None
        open_incidents = storage.get_open_incidents()
        assert len(open_incidents) == 1
        assert open_incidents[0].incident_type == "ISP_OUTAGE"
        assert open_incidents[0].started_at == (t0 + timedelta(seconds=20)).isoformat()

        # One healthy cycle is not enough to close (needs 2)
        analyzer.process_cycle(_make_cycle(t0 + timedelta(seconds=40), gw_ok=True, pub_rtts=(20.0, 22.0)))
        assert analyzer.active_incident_id is not None

        # Second healthy cycle closes the incident with ended_at = first healthy cycle (t0 + 40s)
        analyzer.process_cycle(_make_cycle(t0 + timedelta(seconds=45), gw_ok=True, pub_rtts=(19.0, 21.0)))
        assert analyzer.active_incident_id is None

        incidents = storage.get_incidents()
        assert len(incidents) == 1
        assert incidents[0].resolved is True
        assert incidents[0].ended_at == (t0 + timedelta(seconds=40)).isoformat()
        assert incidents[0].duration_sec == 20.0
    finally:
        storage.close()


def test_degraded_burst_metrics_and_startup_recovery(tmp_path) -> None:
    db_path = tmp_path / "recovery.db"
    thresh = ThresholdsConfig(
        high_latency_ms=100.0,
        packet_loss_pct=5.0,
        outage_consecutive_failures=2,
        recovery_consecutive_successes=2,
    )
    t0 = datetime(2026, 12, 14, 15, 0, 0, tzinfo=timezone.utc)

    storage1 = Storage(db_path)
    try:
        analyzer1 = ConnectionAnalyzer(storage=storage1, thresholds=thresh)
        analyzer1.process_cycle(_make_cycle(t0, gw_ok=True, pub_rtts=(140.0, 160.0), pub_losses=(10.0, 10.0)))
        analyzer1.process_cycle(
            _make_cycle(t0 + timedelta(seconds=10), gw_ok=True, pub_rtts=(200.0, 220.0), pub_losses=(20.0, 20.0))
        )
        assert analyzer1.active_incident_id is not None
        open_inc = storage1.get_open_incidents()
        assert len(open_inc) == 1
        assert open_inc[0].incident_type == "DEGRADED_BURST"
        assert open_inc[0].max_rtt_ms == 210.0
    finally:
        storage1.close()

    # Simulate restart after crash: new analyzer recovers unclosed incident
    storage2 = Storage(db_path)
    try:
        ConnectionAnalyzer(storage=storage2, thresholds=thresh)
        assert storage2.get_open_incidents() == []
        recovered = storage2.get_incidents()
        assert len(recovered) == 1
        assert recovered[0].resolved is True
        assert recovered[0].duration_sec == 10.0
    finally:
        storage2.close()


def test_dns_outage_classification_and_persistence() -> None:
    storage = Storage(":memory:")
    try:
        thresh = ThresholdsConfig(
            high_latency_ms=100.0,
            packet_loss_pct=5.0,
            outage_consecutive_failures=2,
            recovery_consecutive_successes=1,
        )
        analyzer = ConnectionAnalyzer(storage=storage, thresholds=thresh)
        t0 = datetime(2026, 12, 14, 16, 0, 0, tzinfo=timezone.utc)

        # Public & gateway healthy, all DNS probes fail -> DNS_OUTAGE
        for step in (0, 5):
            cycle = _make_cycle(t0 + timedelta(seconds=step), gw_ok=True, pub_rtts=(18.0, 20.0))
            cycle.dns_results = [
                TargetProbeResult(
                    target="1.1.1.1",
                    target_type="dns",
                    reachable=False,
                    rtt_ms=None,
                    jitter_ms=None,
                    packet_loss_pct=100.0,
                    probe_method="dns",
                ),
                TargetProbeResult(
                    target="8.8.8.8",
                    target_type="dns",
                    reachable=False,
                    rtt_ms=None,
                    jitter_ms=None,
                    packet_loss_pct=100.0,
                    probe_method="dns",
                ),
            ]
            outcome = analyzer.process_cycle(cycle)
            assert outcome.classification == CycleClassification.DNS_OUTAGE
            assert outcome.dns_reachable is False
            assert outcome.dns_avg_rtt_ms is None

        open_inc = storage.get_open_incidents()
        assert len(open_inc) == 1
        assert open_inc[0].incident_type == "DNS_OUTAGE"

        # Verify target_type="dns" rows persisted
        rows = storage.get_measurements()
        dns_rows = [r for r in rows if r.target_type == "dns"]
        assert len(dns_rows) == 4
        assert all(r.status == "UNREACHABLE" for r in dns_rows)

        # Recovery when DNS responds
        ok_cycle = _make_cycle(t0 + timedelta(seconds=10), gw_ok=True, pub_rtts=(18.0, 20.0))
        ok_cycle.dns_results = [
            TargetProbeResult(
                target="1.1.1.1",
                target_type="dns",
                reachable=True,
                rtt_ms=14.0,
                jitter_ms=0.0,
                packet_loss_pct=0.0,
                probe_method="dns",
            )
        ]
        ok_outcome = analyzer.process_cycle(ok_cycle)
        assert ok_outcome.classification == CycleClassification.OK
        assert ok_outcome.dns_reachable is True
        assert ok_outcome.dns_avg_rtt_ms == 14.0
        assert analyzer.active_incident_id is None
    finally:
        storage.close()
