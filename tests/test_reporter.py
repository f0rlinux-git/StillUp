"""Unit tests for StillUp OLED Dark report generation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from stillup.reporter import compute_summary, generate_report
from stillup.storage import Incident, Measurement


def test_compute_summary_includes_p99_and_dns_outages() -> None:
    end_dt = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
    start_dt = end_dt - timedelta(minutes=10)

    measurements = []
    for idx in range(10):
        ts = (start_dt + timedelta(minutes=idx)).isoformat()
        measurements.append(
            Measurement(
                timestamp_utc=ts,
                target="1.1.1.1",
                target_type="public",
                rtt_ms=10.0 + idx * 5.0,
                jitter_ms=1.5,
                packet_loss_pct=0.0,
                status="OK",
            )
        )
        measurements.append(
            Measurement(
                timestamp_utc=ts,
                target="192.168.1.1",
                target_type="gateway",
                rtt_ms=2.0,
                jitter_ms=0.2,
                packet_loss_pct=0.0,
                status="OK",
            )
        )

    incidents = [
        Incident(
            id=1,
            started_at=(start_dt + timedelta(minutes=1)).isoformat(),
            ended_at=(start_dt + timedelta(minutes=2)).isoformat(),
            duration_sec=60.0,
            incident_type="ISP_OUTAGE",
            max_rtt_ms=None,
            avg_loss_pct=100.0,
            resolved=True,
        ),
        Incident(
            id=2,
            started_at=(start_dt + timedelta(minutes=4)).isoformat(),
            ended_at=(start_dt + timedelta(minutes=4, seconds=30)).isoformat(),
            duration_sec=30.0,
            incident_type="LOCAL_OUTAGE",
            max_rtt_ms=None,
            avg_loss_pct=100.0,
            resolved=True,
        ),
        Incident(
            id=3,
            started_at=(start_dt + timedelta(minutes=6)).isoformat(),
            ended_at=(start_dt + timedelta(minutes=6, seconds=30)).isoformat(),
            duration_sec=30.0,
            incident_type="DNS_OUTAGE",
            max_rtt_ms=25.0,
            avg_loss_pct=0.0,
            resolved=True,
        ),
        Incident(
            id=4,
            started_at=(start_dt + timedelta(minutes=8)).isoformat(),
            ended_at=(start_dt + timedelta(minutes=9)).isoformat(),
            duration_sec=60.0,
            incident_type="DEGRADED_BURST",
            max_rtt_ms=180.0,
            avg_loss_pct=10.0,
            resolved=True,
        ),
    ]

    summary = compute_summary(measurements, incidents, start_dt, end_dt)
    assert summary.total_cycles == 10
    assert summary.isp_outage_count == 1
    assert summary.local_outage_count == 1
    assert summary.dns_outage_count == 1
    assert summary.degraded_count == 1
    assert summary.outage_count == 3
    assert summary.total_downtime_sec == 120.0
    assert summary.p95_latency_ms is not None
    assert summary.p99_latency_ms is not None
    assert summary.p99_latency_ms >= summary.p95_latency_ms


def test_generate_report_outputs_oled_dark_assets(tmp_path: Path) -> None:
    end_dt = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
    start_dt = end_dt - timedelta(minutes=5)

    measurements = [
        Measurement(
            timestamp_utc=(start_dt + timedelta(minutes=idx)).isoformat(),
            target="1.1.1.1",
            target_type="public",
            rtt_ms=20.0 + idx * 2.0,
            jitter_ms=1.2,
            packet_loss_pct=0.0,
            status="OK",
        )
        for idx in range(5)
    ]
    incidents = [
        Incident(
            id=1,
            started_at=(start_dt + timedelta(minutes=2)).isoformat(),
            ended_at=(start_dt + timedelta(minutes=3)).isoformat(),
            duration_sec=60.0,
            incident_type="DNS_OUTAGE",
            max_rtt_ms=24.0,
            avg_loss_pct=0.0,
            resolved=True,
        )
    ]

    generated = generate_report(
        measurements=measurements,
        incidents=incidents,
        start_utc=start_dt,
        end_utc=end_dt,
        output_dir=tmp_path,
        high_latency_ms=100.0,
        report_timestamp=end_dt,
        sla_target_pct=99.5,
    )

    png_bytes = generated.png_path.read_bytes()
    assert png_bytes.startswith(b"\x89PNG")

    md_text = generated.markdown_path.read_text(encoding="utf-8")
    assert "SLA Target: 99.5%" in md_text
    assert "Avg / P95 / P99 Latency" in md_text
    assert "DNS: 1" in md_text

    html_text = generated.html_path.read_text(encoding="utf-8")
    assert "#0F172A" in html_text
    assert "data:image/png;base64," in html_text
    assert "badge-DNS_OUTAGE" in html_text
    assert "@media print" in html_text
    assert "f0rlinux" in html_text


def test_generate_report_handles_empty_window(tmp_path: Path) -> None:
    end_dt = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
    start_dt = end_dt - timedelta(hours=1)

    generated = generate_report(
        measurements=[],
        incidents=[],
        start_utc=start_dt,
        end_utc=end_dt,
        output_dir=tmp_path,
        report_timestamp=end_dt,
    )

    assert generated.png_path.is_file()
    assert generated.png_path.read_bytes().startswith(b"\x89PNG")
    assert generated.html_path.is_file()
    assert generated.markdown_path.is_file()
    assert generated.summary.total_cycles == 0
