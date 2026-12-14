"""Tests for config helpers, MonitorService, and local HTTP/SSE web server."""

from __future__ import annotations

import json
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pytest

from stillup.collector import ProbeCycleResult, TargetProbeResult
from stillup.config import StillUpConfig, config_from_dict, load_config, parse_duration, save_config
from stillup.monitor import MonitorService
from stillup.storage import Storage
from stillup.web_server import create_server


class _FakeCollector:
    """Deterministic async collector for unit and integration tests."""

    def __init__(self) -> None:
        self.public_targets = ["1.1.1.1", "8.8.8.8"]
        self.gateway_setting = "auto"
        self.packets_per_probe = 3
        self.timeout_sec = 2.0
        self._icmp_blocked = False

    @property
    def using_tcp_fallback(self) -> bool:
        return self._icmp_blocked

    async def probe_cycle(self) -> ProbeCycleResult:
        ts = datetime.now(timezone.utc).isoformat()
        return ProbeCycleResult(
            timestamp_utc=ts,
            gateway_result=TargetProbeResult(
                target="192.168.1.1",
                target_type="gateway",
                reachable=True,
                rtt_ms=2.1,
                jitter_ms=0.3,
                packet_loss_pct=0.0,
                probe_method="icmp",
            ),
            public_results=[
                TargetProbeResult(
                    target="1.1.1.1",
                    target_type="public",
                    reachable=True,
                    rtt_ms=18.5,
                    jitter_ms=1.1,
                    packet_loss_pct=0.0,
                    probe_method="icmp",
                ),
                TargetProbeResult(
                    target="8.8.8.8",
                    target_type="public",
                    reachable=True,
                    rtt_ms=21.0,
                    jitter_ms=1.4,
                    packet_loss_pct=0.0,
                    probe_method="icmp",
                ),
            ],
        )


@pytest.fixture()
def test_env(tmp_path: Path):
    cfg_path = tmp_path / "config.yaml"
    db_path = tmp_path / "data" / "stillup.db"
    reports_dir = tmp_path / "reports"
    cfg = StillUpConfig(
        probe_interval_sec=0.5,
        db_path=str(db_path),
        reports_dir=str(reports_dir),
    )
    save_config(cfg, cfg_path)
    storage = Storage(db_path)
    collector = _FakeCollector()
    service = MonitorService(
        config=cfg,
        config_path=cfg_path,
        storage=storage,
        collector=collector,  # type: ignore[arg-type]
    )
    server, url = create_server(service, host="127.0.0.1", port=0, allow_port_fallback=False)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield service, url, cfg_path, reports_dir
    finally:
        server.shutdown()
        server.server_close()
        service.shutdown()


def _http_get(url: str) -> tuple[int, str, bytes]:
    with urllib.request.urlopen(url, timeout=5.0) as resp:
        return resp.status, resp.headers.get("Content-Type", ""), resp.read()


def _http_post_json(url: str, payload: dict) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10.0) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def test_config_helpers_and_validation(tmp_path: Path) -> None:
    assert parse_duration("15m").total_seconds() == 900
    assert parse_duration("1h30m").total_seconds() == 5400
    assert parse_duration("7d").days == 7
    with pytest.raises(ValueError):
        parse_duration("0m")
    with pytest.raises(ValueError):
        parse_duration("invalid")

    cfg = config_from_dict(
        {
            "probe_interval_sec": 3,
            "public_targets": "1.1.1.1, 9.9.9.9",
            "thresholds": {"high_latency_ms": 120.0},
        }
    )
    assert cfg.probe_interval_sec == 3.0
    assert cfg.public_targets == ["1.1.1.1", "9.9.9.9"]
    assert cfg.thresholds.high_latency_ms == 120.0

    with pytest.raises(ValueError):
        config_from_dict({"probe_interval_sec": -1})

    target = tmp_path / "saved.yaml"
    save_config(cfg, target)
    reloaded = load_config(target)
    assert reloaded.public_targets == ["1.1.1.1", "9.9.9.9"]
    assert reloaded.thresholds.high_latency_ms == 120.0


def test_monitor_service_lifecycle_and_logs(tmp_path: Path) -> None:
    cfg = StillUpConfig(
        probe_interval_sec=0.2,
        db_path=str(tmp_path / "m.db"),
        reports_dir=str(tmp_path / "rep"),
    )
    service = MonitorService(
        config=cfg,
        config_path=tmp_path / "config.yaml",
        storage=Storage(cfg.db_path),
        collector=_FakeCollector(),  # type: ignore[arg-type]
    )
    try:
        q = service.subscribe()
        assert service.start() is True
        assert service.is_running is True
        time.sleep(0.35)
        assert service.stop() is True
        assert service.is_running is False

        probe = service.trigger_probe_now()
        assert probe["classification"] == "OK"

        logs = service.get_logs(limit=50, category="PROBE")
        assert len(logs) >= 1
        assert any("public_rtt=19.8ms" in entry["message"] for entry in logs)

        events = []
        while not q.empty():
            events.append(q.get_nowait())
        assert any(ev and ev[0] == "probe" for ev in events)
        service.unsubscribe(q)
    finally:
        service.shutdown()


def test_static_assets_are_offline_first(test_env) -> None:
    _, url, _, _ = test_env
    for path, expected_ctype in [
        ("/", "text/html"),
        ("/favicon.ico", "image/x-icon"),
        ("/static/logo.png", "image/png"),
        ("/static/styles.css", "text/css"),
        ("/static/app.js", "application/javascript"),
    ]:
        status, ctype, raw = _http_get(f"{url}{path}")
        assert status == 200
        assert expected_ctype in ctype
        if path in ("/", "/static/styles.css", "/static/app.js"):
            text = raw.decode("utf-8")
            assert "fonts.googleapis.com" not in text
            assert "cdn.jsdelivr.net" not in text
            assert "unpkg.com" not in text
            if path == "/":
                assert "f0rlinux" in text
                assert "https://github.com/f0rlinux-git" in text
                assert "jitter-loss-chart" in text
                assert "overview-bandwidth-chart" in text
                assert "view-diagnostics" in text
                assert "lang-tr" in text


def test_rest_api_endpoints_and_security(test_env) -> None:
    service, url, _, _ = test_env
    service.trigger_probe_now()

    status, _, raw = _http_get(f"{url}/api/bootstrap")
    assert status == 200
    boot = json.loads(raw.decode("utf-8"))
    assert boot["author"] == "f0rlinux"
    assert "config" in boot
    assert "summary_24h" in boot
    assert len(boot["latest_targets"]) == 3

    status, _, raw = _http_get(f"{url}/api/timeseries?window=1h")
    assert status == 200
    ts_data = json.loads(raw.decode("utf-8"))
    assert len(ts_data["points"]) >= 1

    status, _, raw = _http_get(f"{url}/api/logs?level=ALL&category=PROBE")
    assert status == 200
    assert len(json.loads(raw.decode("utf-8"))["logs"]) >= 1

    status, _, raw = _http_get(f"{url}/api/apps?top=5")
    assert status == 200
    assert "apps" in json.loads(raw.decode("utf-8"))

    # Generate demo report and verify listing + file serving + path traversal protection
    status, gen = _http_post_json(f"{url}/api/reports/generate", {"demo": True, "window": "24h"})
    assert status == 200
    assert gen["png_url"].startswith("/api/reports/file/")

    status, _, raw = _http_get(f"{url}/api/reports")
    assert status == 200
    reports = json.loads(raw.decode("utf-8"))["reports"]
    assert any(r["stem"] == gen["stem"] for r in reports)

    status, ctype, png_bytes = _http_get(f"{url}{gen['png_url']}")
    assert status == 200
    assert "image/png" in ctype
    assert png_bytes.startswith(b"\x89PNG")

    with pytest.raises(urllib.error.HTTPError) as exc_info:
        urllib.request.urlopen(f"{url}/api/reports/file/..%2Fconfig.yaml", timeout=5.0)
    assert exc_info.value.code in (400, 404)

    # CSV export
    with urllib.request.urlopen(f"{url}/api/export/csv?window=24h&type=measurements", timeout=5.0) as resp:
        assert resp.status == 200
        assert "text/csv" in resp.headers.get("Content-Type", "")
        assert "attachment;" in resp.headers.get("Content-Disposition", "")
        csv_text = resp.read().decode("utf-8")
        assert "timestamp_utc,target,target_type" in csv_text

    # Config update & validation
    status, updated = _http_post_json(f"{url}/api/config", {"probe_interval_sec": 7.5})
    assert status == 200
    assert updated["probe_interval_sec"] == 7.5

    with pytest.raises(urllib.error.HTTPError) as bad_cfg:
        _http_post_json(f"{url}/api/config", {"probe_interval_sec": 0})
    assert bad_cfg.value.code == 400


def test_sse_stream_emits_initial_state(test_env) -> None:
    _, url, _, _ = test_env
    req = urllib.request.Request(f"{url}/api/stream", method="GET")
    with urllib.request.urlopen(req, timeout=5.0) as resp:
        assert resp.status == 200
        assert "text/event-stream" in resp.headers.get("Content-Type", "")
        first_line = resp.readline().decode("utf-8")
        second_line = resp.readline().decode("utf-8")
        assert first_line.strip() == "event: state"
        assert second_line.startswith("data: ")


def test_diagnostics_sse_endpoints_and_validation(test_env, monkeypatch) -> None:
    from stillup import web_server
    from stillup.diagnostics import PingSample, TracerouteHop

    _, url, _, _ = test_env

    for bad_url in [
        f"{url}/api/diagnostics/ping?target=-bad",
        f"{url}/api/diagnostics/traceroute?target=1.1.1.1;whoami",
    ]:
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(bad_url, timeout=5.0)
        assert exc_info.value.code == 400

    async def _fake_stream_ping(target: str, count: int = 4, timeout_sec: float = 2.0, interval_sec: float = 0.5):
        for seq in range(1, count + 1):
            yield PingSample(
                seq=seq,
                target=target,
                reachable=True,
                rtt_ms=12.0 + seq,
                method="icmp",
                timestamp_utc="2026-12-14T12:00:00+00:00",
            )

    def _fake_iter_traceroute(target: str, max_hops: int = 20, timeout_sec: float = 2.0, resolve_dns: bool = False, cancel_event=None):
        yield TracerouteHop(hop=1, ip="192.168.1.1", rtts_ms=[1.0, 1.2, 1.1], avg_rtt_ms=1.1, timed_out=False, raw_line="1 ...")
        yield TracerouteHop(hop=2, ip=target, rtts_ms=[10.0, 11.0, 10.5], avg_rtt_ms=10.5, timed_out=False, raw_line="2 ...")

    monkeypatch.setattr(web_server, "stream_ping", _fake_stream_ping)
    monkeypatch.setattr(web_server, "iter_traceroute", _fake_iter_traceroute)

    with urllib.request.urlopen(f"{url}/api/diagnostics/ping?target=1.1.1.1&count=2", timeout=5.0) as resp:
        assert resp.status == 200
        body = resp.read().decode("utf-8")
        assert "event: start" in body
        assert "event: sample" in body
        assert "event: done" in body

    with urllib.request.urlopen(f"{url}/api/diagnostics/traceroute?target=1.1.1.1&max_hops=3", timeout=5.0) as resp:
        assert resp.status == 200
        body = resp.read().decode("utf-8")
        assert "event: start" in body
        assert "event: hop" in body
        assert "event: done" in body


def test_phase1_interface_bootstrap_and_diag_sse(test_env, monkeypatch) -> None:
    from stillup import web_server

    _, url, _, _ = test_env

    # Config supports dns_targets and dns_query_domain
    cfg = config_from_dict({"dns_targets": "1.1.1.1, 9.9.9.9", "dns_query_domain": "cloudflare.com"})
    assert cfg.dns_targets == ["1.1.1.1", "9.9.9.9"]
    assert cfg.dns_query_domain == "cloudflare.com"

    # GET /api/interface
    status, ctype, raw = _http_get(f"{url}/api/interface")
    assert status == 200
    assert "application/json" in ctype
    iface = json.loads(raw.decode("utf-8"))
    assert iface["interface_type"] in ("Wi-Fi", "Ethernet", "Other")
    assert "link_speed_mbps" in iface
    assert "wifi_signal_pct" in iface
    assert isinstance(iface["is_up"], bool)

    # GET /api/bootstrap includes interface_info, dns_reachable, dns_avg_rtt_ms
    status, _, raw = _http_get(f"{url}/api/bootstrap")
    assert status == 200
    boot = json.loads(raw.decode("utf-8"))
    assert "interface_info" in boot
    assert "dns_reachable" in boot
    assert "dns_avg_rtt_ms" in boot
    assert boot["config"]["dns_targets"] == ["1.1.1.1", "8.8.8.8"]

    # Mock MTR and Bufferbloat SSE endpoints
    def _fake_iter_mtr(target: str, cycles: int = 5, max_hops: int = 20, timeout_sec: float = 1.5, cancel_event=None):
        yield {
            "cycle": 1,
            "total_cycles": cycles,
            "hops": [
                {
                    "hop": 1,
                    "ip": "192.168.1.1",
                    "sent": 1,
                    "received": 1,
                    "loss_pct": 0.0,
                    "last_ms": 1.2,
                    "avg_ms": 1.2,
                    "best_ms": 1.2,
                    "worst_ms": 1.2,
                }
            ],
        }

    def _fake_bufferbloat(target: str = "1.1.1.1", cancel_event=None, duration_sec: float = 10.0):
        yield {"event": "phase", "phase": "idle", "progress": 10, "target": target, "duration_sec": duration_sec}
        yield {"event": "sample", "phase": "download", "elapsed_sec": 0.5, "total_sec": duration_sec, "progress_pct": 50, "rtt_ms": 18.0, "dl_mbps": 95.4, "ul_mbps": 0.0}
        yield {
            "event": "done",
            "target": target,
            "duration_sec": duration_sec,
            "idle_rtt_ms": 12.0,
            "loaded_rtt_ms": 20.0,
            "delta_ms": 8.0,
            "download_mbps": 95.4,
            "upload_mbps": 24.2,
            "dl_grade": "A",
            "ul_grade": "A",
            "grade": "A",
            "offline_note": None,
        }

    monkeypatch.setattr(web_server, "iter_mtr", _fake_iter_mtr)
    monkeypatch.setattr(web_server, "run_bufferbloat_test", _fake_bufferbloat)

    with urllib.request.urlopen(f"{url}/api/diagnostics/mtr?target=1.1.1.1&cycles=2&max_hops=10", timeout=5.0) as resp:
        assert resp.status == 200
        assert resp.headers.get("Connection", "").lower() == "close"
        body = resp.read().decode("utf-8")
        assert "event: start" in body
        assert "event: update" in body
        assert "event: done" in body

    with urllib.request.urlopen(f"{url}/api/diagnostics/bufferbloat?target=1.1.1.1&duration=5", timeout=5.0) as resp:
        assert resp.status == 200
        assert resp.headers.get("Connection", "").lower() == "close"
        body = resp.read().decode("utf-8")
        assert "event: start" in body
        assert "event: phase" in body
        assert "event: sample" in body
        assert "event: done" in body
        assert "upload_mbps" in body


def test_phase2_incident_snapshots_and_test_alert_endpoints(test_env) -> None:
    service, url, _, _ = test_env

    # Save a snapshot and fetch via GET /api/incidents/<id>/snapshots
    inc_id = service.storage.open_incident(
        started_at="2026-12-14T16:15:00+00:00",
        incident_type="ISP_OUTAGE",
        max_rtt_ms=None,
        avg_loss_pct=100.0,
    )
    service.storage.save_incident_snapshot(
        incident_id=inc_id,
        snapshot_type="apps",
        payload={"total_active_connections": 2, "apps": []},
    )
    status, _, raw = _http_get(f"{url}/api/incidents/{inc_id}/snapshots")
    assert status == 200
    snap_data = json.loads(raw.decode("utf-8"))
    assert snap_data["incident_id"] == inc_id
    assert len(snap_data["snapshots"]) == 1
    assert snap_data["snapshots"][0]["snapshot_type"] == "apps"

    with pytest.raises(urllib.error.HTTPError) as bad_id:
        urllib.request.urlopen(f"{url}/api/incidents/notanint/snapshots", timeout=5.0)
    assert bad_id.value.code == 400

    # POST /api/alerts/test
    status, res = _http_post_json(f"{url}/api/alerts/test", {})
    assert status == 200
    assert res["ok"] is True
    assert res["webhook_configured"] is False


def test_phase3_analytics_heatmap_per_target_and_evidence(test_env) -> None:
    from stillup.connections import compute_network_profile_id
    from stillup.storage import Measurement

    service, url, _, _ = test_env

    # Privacy-safe profile ID hash
    pid = compute_network_profile_id("192.168.1.1")
    assert len(pid) == 12
    assert "192.168.1.1" not in pid

    # Config sla_target_pct validation
    assert config_from_dict({"sla_target_pct": 99.9}).sla_target_pct == 99.9
    with pytest.raises(ValueError):
        config_from_dict({"sla_target_pct": 0})
    with pytest.raises(ValueError):
        config_from_dict({"sla_target_pct": 101})

    now_iso = datetime.now(timezone.utc).isoformat()
    service.storage.insert_measurements(
        [
            Measurement(
                timestamp_utc=now_iso,
                target="1.1.1.1",
                target_type="public",
                rtt_ms=14.5,
                jitter_ms=1.0,
                packet_loss_pct=0.0,
                status="OK",
                profile_id=pid,
            ),
            Measurement(
                timestamp_utc=now_iso,
                target="8.8.8.8",
                target_type="public",
                rtt_ms=22.0,
                jitter_ms=1.5,
                packet_loss_pct=0.0,
                status="OK",
                profile_id=pid,
            ),
        ]
    )

    # Bootstrap includes profiles & current_profile
    status, _, raw = _http_get(f"{url}/api/bootstrap")
    assert status == 200
    boot = json.loads(raw.decode("utf-8"))
    assert "current_profile" in boot
    assert pid in boot["profiles"]

    # Timeseries includes per_target
    status, _, raw = _http_get(f"{url}/api/timeseries?window=1h&profile={pid}")
    assert status == 200
    ts_data = json.loads(raw.decode("utf-8"))
    assert "per_target" in ts_data
    assert "1.1.1.1" in ts_data["per_target"]
    assert "8.8.8.8" in ts_data["per_target"]

    # Heatmap endpoint
    status, _, raw = _http_get(f"{url}/api/analytics/heatmap?days=7&profile={pid}")
    assert status == 200
    hm = json.loads(raw.decode("utf-8"))
    assert hm["days"] == 7
    assert hm["sla_target_pct"] == 99.5
    assert len(hm["grid"]) == 168
    populated = [cell for cell in hm["grid"] if cell["sample_count"] > 0]
    assert len(populated) == 1
    assert populated[0]["sample_count"] == 2

    # Evidence Pack HTML in EN and TR
    for lang, expected_title in [
        ("en", "ISP Evidence Pack"),
        ("tr", "ISS Kanit Paketi"),
    ]:
        status, ctype, raw = _http_get(f"{url}/api/reports/evidence?window=7d&lang={lang}&profile={pid}")
        assert status == 200
        assert "text/html" in ctype
        html_doc = raw.decode("utf-8")
        assert expected_title in html_doc
        assert "f0rlinux" in html_doc
        assert "https://github.com/f0rlinux-git" in html_doc
        assert "@media print" in html_doc


def test_phase4_maintenance_endpoints(test_env) -> None:
    _, url, _, _ = test_env

    # GET /api/maintenance/stats
    status, _, raw = _http_get(f"{url}/api/maintenance/stats")
    assert status == 200
    stats = json.loads(raw.decode("utf-8"))
    assert "size_bytes" in stats
    assert "measurements_count" in stats
    assert "incidents_count" in stats
    assert "snapshots_count" in stats
    assert stats["journal_mode"] == "wal"

    # POST /api/maintenance/vacuum
    status, vac = _http_post_json(f"{url}/api/maintenance/vacuum", {})
    assert status == 200
    assert vac["size_bytes"] > 0

    # GET /api/maintenance/backup
    with urllib.request.urlopen(f"{url}/api/maintenance/backup", timeout=5.0) as resp:
        assert resp.status == 200
        assert resp.headers.get("Content-Type") == "application/octet-stream"
        disp = resp.headers.get("Content-Disposition", "")
        assert "attachment; filename=\"stillup_backup_" in disp
        backup_bytes = resp.read()
        assert backup_bytes.startswith(b"SQLite format 3\x00")
