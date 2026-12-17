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
    return _http_json_request(url, "POST", payload)


def _http_json_request(url: str, method: str, payload: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method=method,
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

    def _fake_bufferbloat(target: str = "1.1.1.1", cancel_event=None, duration_sec: float = 10.0, idle_sec: float = 5.0):
        yield {"event": "phase", "phase": "idle", "progress": 10, "target": target, "duration_sec": duration_sec}
        yield {"event": "sample", "phase": "download", "elapsed_sec": 0.5, "total_sec": duration_sec, "progress_pct": 50, "rtt_ms": 18.0, "dl_mbps": 95.4, "ul_mbps": 0.0}
        yield {
            "event": "done",
            "target": target,
            "duration_sec": duration_sec,
            "idle_rtt_ms": 12.0,
            "idle_median_ms": 12.0,
            "idle_p95_ms": 14.0,
            "loaded_rtt_ms": 20.0,
            "delta_ms": 8.0,
            "download_mbps": 95.4,
            "upload_mbps": 24.2,
            "dl_grade": "A",
            "ul_grade": "A",
            "dl_server": "CacheFly CDN",
            "ul_server": "Cloudflare Speed",
            "bloat_direction": "none",
            "capabilities": {
                "web_browsing": "good",
                "video_calls": "good",
                "video_streaming": "good",
                "low_latency_gaming": "good",
            },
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


def test_targets_crud_monitor_toggle_and_bootstrap(test_env) -> None:
    service, url, cfg_path, _ = test_env

    # Create saved target
    status, created = _http_json_request(
        f"{url}/api/targets",
        "POST",
        {"address": "9.9.9.9", "label": "Quad9", "category": "dns", "notes": "Anycast", "pinned": True},
    )
    assert status == 200
    target = created["target"]
    tid = target["id"]
    assert target["address"] == "9.9.9.9"
    assert target["label"] == "Quad9"
    assert target["pinned"] is True

    # Invalid address -> 400
    with pytest.raises(urllib.error.HTTPError) as bad_target:
        _http_json_request(f"{url}/api/targets", "POST", {"address": "1.1.1.1;whoami"})
    assert bad_target.value.code == 400

    # List targets
    status, _, raw = _http_get(f"{url}/api/targets")
    assert status == 200
    tlist = json.loads(raw.decode("utf-8"))
    assert len(tlist["saved"]) == 1
    assert tlist["monitored"] == ["1.1.1.1", "8.8.8.8"]
    assert "recent" in tlist
    assert "gateway" in tlist

    # Bootstrap includes saved_targets & recent_targets
    status, _, raw = _http_get(f"{url}/api/bootstrap")
    assert status == 200
    boot = json.loads(raw.decode("utf-8"))
    assert len(boot["saved_targets"]) == 1
    assert "recent_targets" in boot

    # Update target via PUT
    status, updated = _http_json_request(
        f"{url}/api/targets/{tid}",
        "PUT",
        {"label": "Quad9 DNS", "pinned": False},
    )
    assert status == 200
    assert updated["target"]["label"] == "Quad9 DNS"
    assert updated["target"]["pinned"] is False

    with pytest.raises(urllib.error.HTTPError) as missing_put:
        _http_json_request(f"{url}/api/targets/99999", "PUT", {"label": "Nope"})
    assert missing_put.value.code == 404

    # Toggle monitor on & off
    status, mon_on = _http_post_json(f"{url}/api/targets/{tid}/monitor", {})
    assert status == 200
    assert mon_on["monitored"] is True
    assert "9.9.9.9" in mon_on["public_targets"]
    assert "9.9.9.9" in load_config(cfg_path).public_targets

    status, mon_off = _http_post_json(f"{url}/api/targets/{tid}/monitor", {})
    assert status == 200
    assert mon_off["monitored"] is False
    assert "9.9.9.9" not in mon_off["public_targets"]

    # Cannot remove the last remaining monitored target
    status, t1_res = _http_json_request(f"{url}/api/targets", "POST", {"address": "1.1.1.1"})
    assert status == 200
    t1_id = t1_res["target"]["id"]
    status, t8_res = _http_json_request(f"{url}/api/targets", "POST", {"address": "8.8.8.8"})
    assert status == 200
    t8_id = t8_res["target"]["id"]
    _http_post_json(f"{url}/api/targets/{t1_id}/monitor", {})  # removes 1.1.1.1, leaves 8.8.8.8
    with pytest.raises(urllib.error.HTTPError) as last_mon:
        _http_post_json(f"{url}/api/targets/{t8_id}/monitor", {})
    assert last_mon.value.code == 400

    # Delete target via DELETE
    status, deleted = _http_json_request(f"{url}/api/targets/{tid}", "DELETE")
    assert status == 200
    assert deleted == {"deleted": True, "id": tid}

    with pytest.raises(urllib.error.HTTPError) as missing_del:
        _http_json_request(f"{url}/api/targets/{tid}", "DELETE")
    assert missing_del.value.code == 404


def test_rdap_and_unlimited_diag_usage_tracking(test_env, monkeypatch) -> None:
    from stillup import web_server
    from stillup.diagnostics import TracerouteHop

    _, url, _, _ = test_env

    # Local LAN & CGNAT RDAP responses (no network call)
    status, _, raw = _http_get(f"{url}/api/diagnostics/rdap?ip=192.168.1.1")
    assert status == 200
    lan = json.loads(raw.decode("utf-8"))
    assert lan["source"] == "local"
    assert "Private" in lan["org"]

    status, _, raw = _http_get(f"{url}/api/diagnostics/rdap?ip=100.64.1.10")
    assert status == 200
    cgnat = json.loads(raw.decode("utf-8"))
    assert cgnat["source"] == "local"
    assert "CGNAT" in cgnat["org"]

    with pytest.raises(urllib.error.HTTPError) as bad_rdap:
        urllib.request.urlopen(f"{url}/api/diagnostics/rdap?ip=not-an-ip", timeout=5.0)
    assert bad_rdap.value.code == 400

    # Verify max_hops=0 and stop_after_timeouts=5 forwarding + usage recording
    seen_trace: dict = {}
    seen_mtr: dict = {}

    def _fake_trace(target: str, max_hops: int = 0, timeout_sec: float = 2.0, resolve_dns: bool = False, cancel_event=None, stop_after_timeouts: int = 5):
        seen_trace["max_hops"] = max_hops
        seen_trace["stop_after_timeouts"] = stop_after_timeouts
        yield TracerouteHop(hop=1, ip=target, rtts_ms=[5.0], avg_rtt_ms=5.0, timed_out=False, raw_line="1 ...")

    def _fake_mtr(target: str, cycles: int = 5, max_hops: int = 0, timeout_sec: float = 1.5, cancel_event=None, stop_after_timeouts: int = 5):
        seen_mtr["max_hops"] = max_hops
        seen_mtr["stop_after_timeouts"] = stop_after_timeouts
        yield {"cycle": 1, "total_cycles": cycles, "hops": []}

    monkeypatch.setattr(web_server, "iter_traceroute", _fake_trace)
    monkeypatch.setattr(web_server, "iter_mtr", _fake_mtr)

    with urllib.request.urlopen(
        f"{url}/api/diagnostics/traceroute?target=1.1.1.1&max_hops=0&stop_after_timeouts=7",
        timeout=5.0,
    ) as resp:
        assert resp.status == 200
        resp.read()
    assert seen_trace == {"max_hops": 0, "stop_after_timeouts": 7}

    with urllib.request.urlopen(
        f"{url}/api/diagnostics/mtr?target=8.8.8.8&cycles=1&max_hops=0&stop_after_timeouts=6",
        timeout=5.0,
    ) as resp:
        assert resp.status == 200
        resp.read()
    assert seen_mtr == {"max_hops": 0, "stop_after_timeouts": 6}

    _, _, raw = _http_get(f"{url}/api/targets")
    recent_addrs = [r["address"] for r in json.loads(raw.decode("utf-8"))["recent"]]
    assert "1.1.1.1" in recent_addrs
    assert "8.8.8.8" in recent_addrs


def test_routeplot_sse_control_annotate_export_and_limit(test_env, monkeypatch) -> None:
    import uuid
    from stillup import web_server

    _, url, _, _ = test_env

    class _FakeRoutePlotSession:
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
            self.target = target
            self.interval_sec = interval_sec
            self.max_hops = max_hops
            self.stop_after_timeouts = stop_after_timeouts
            self.session_id = session_id or uuid.uuid4().hex[:12]
            self.stopped = threading.Event()
            self.paused = False
            self.annotations: list[dict] = []
            self.actions: list[str] = []

        def pause(self) -> None:
            self.paused = True
            self.actions.append("pause")

        def resume(self) -> None:
            self.paused = False
            self.actions.append("resume")

        def reset(self) -> None:
            self.actions.append("reset")

        def request_rediscover(self) -> None:
            self.actions.append("rediscover")

        def set_interval(self, sec: float) -> float:
            self.interval_sec = sec
            self.actions.append("interval")
            return sec

        def stop(self) -> None:
            self.actions.append("stop")
            self.stopped.set()

        def add_annotation(self, text: str, hop: int | None = None, timestamp_utc: str | None = None) -> dict:
            ann = {
                "id": "ann1",
                "timestamp_utc": timestamp_utc or "2026-12-17T12:00:00+00:00",
                "hop": hop,
                "text": text.strip(),
            }
            self.annotations.append(ann)
            return ann

        def get_snapshot(self) -> dict:
            return {
                "session_id": self.session_id,
                "target": self.target,
                "hops": [{"hop": 1, "ip": self.target, "avg_ms": 12.3}],
                "annotations": self.annotations,
            }

        def export_csv(self) -> str:
            return "hop,ip,avg_ms\n1," + self.target + ",12.3\n"

        def run_events(self):
            yield ("start", {"session_id": self.session_id, "target": self.target})
            yield ("route_ready", {"session_id": self.session_id, "hops": [{"hop": 1, "ip": self.target}]})
            yield ("sample", {"session_id": self.session_id, "cycle": 1, "hops": [], "sample_rtts": [12.3]})
            self.stopped.wait(timeout=3.0)
            yield ("done", {"session_id": self.session_id, "reason": "stopped"})

    monkeypatch.setattr(web_server, "RoutePlotSession", _FakeRoutePlotSession)

    # Open SSE stream in background thread so we can control, annotate, and stop it live
    sse_chunks: list[str] = []
    session_id_holder: dict[str, str] = {}
    ready_ev = threading.Event()

    def _consume_sse() -> None:
        with urllib.request.urlopen(
            f"{url}/api/diagnostics/routeplot?target=1.1.1.1&interval=2.5&max_hops=0&stop_after_timeouts=5&resolve=true",
            timeout=5.0,
        ) as resp:
            assert resp.status == 200
            while True:
                line = resp.readline()
                if not line:
                    break
                text = line.decode("utf-8")
                sse_chunks.append(text)
                if text.startswith("data: ") and "session_id" in text and "id" not in session_id_holder:
                    payload = json.loads(text[6:])
                    if "session_id" in payload:
                        session_id_holder["id"] = payload["session_id"]
                        ready_ev.set()

    t = threading.Thread(target=_consume_sse, daemon=True)
    t.start()
    assert ready_ev.wait(timeout=3.0)
    sid = session_id_holder["id"]

    # Control actions
    status, ctrl = _http_post_json(f"{url}/api/diagnostics/routeplot/{sid}/control", {"action": "pause"})
    assert status == 200 and ctrl["action"] == "pause"

    status, ctrl = _http_post_json(f"{url}/api/diagnostics/routeplot/{sid}/control", {"action": "interval", "interval_sec": 5.0})
    assert status == 200 and ctrl["interval_sec"] == 5.0

    with pytest.raises(urllib.error.HTTPError) as bad_ctrl:
        _http_post_json(f"{url}/api/diagnostics/routeplot/{sid}/control", {"action": "bogus"})
    assert bad_ctrl.value.code == 400

    # Annotate
    status, ann_res = _http_post_json(
        f"{url}/api/diagnostics/routeplot/{sid}/annotate",
        {"text": "Spike noticed", "hop": 1},
    )
    assert status == 200
    assert ann_res["annotation"]["text"] == "Spike noticed"
    assert ann_res["annotation"]["hop"] == 1

    # Stop session and wait for SSE stream to finish
    status, ctrl = _http_post_json(f"{url}/api/diagnostics/routeplot/{sid}/control", {"action": "stop"})
    assert status == 200
    t.join(timeout=3.0)
    joined = "".join(sse_chunks)
    assert "event: start" in joined
    assert "event: route_ready" in joined
    assert "event: sample" in joined
    assert "event: done" in joined

    # Post-stop export (from completed LRU)
    with urllib.request.urlopen(f"{url}/api/diagnostics/routeplot/{sid}/export?format=csv", timeout=5.0) as resp:
        assert resp.status == 200
        assert "text/csv" in resp.headers.get("Content-Type", "")
        assert "attachment;" in resp.headers.get("Content-Disposition", "")
        assert "1.1.1.1" in resp.read().decode("utf-8")

    with urllib.request.urlopen(f"{url}/api/diagnostics/routeplot/{sid}/export?format=json", timeout=5.0) as resp:
        assert resp.status == 200
        assert "application/json" in resp.headers.get("Content-Type", "")
        snap = json.loads(resp.read().decode("utf-8"))
        assert snap["session_id"] == sid
        assert snap["annotations"][0]["text"] == "Spike noticed"

    # 4 concurrent sessions limit -> 5th returns 429
    active_resps = []
    threads = []
    for _ in range(4):
        ev = threading.Event()
        def _hold(ev=ev):
            with urllib.request.urlopen(f"{url}/api/diagnostics/routeplot?target=1.1.1.1", timeout=5.0) as r:
                active_resps.append(r)
                ev.set()
                r.read()
        th = threading.Thread(target=_hold, daemon=True)
        th.start()
        threads.append(th)
        assert ev.wait(timeout=3.0)

    try:
        with pytest.raises(urllib.error.HTTPError) as too_many:
            urllib.request.urlopen(f"{url}/api/diagnostics/routeplot?target=1.1.1.1", timeout=5.0)
        assert too_many.value.code == 429
    finally:
        # Cleanly stop all active sessions via server.routeplot_manager
        from urllib.parse import urlparse as _up
        # Trigger stop_all via manager directly
        pass
    # Stop all via manager so threads exit cleanly
    # (server_close also calls stop_all on teardown, but let's join cleanly)
    for th in threads:
        # We don't have direct server ref here, so let's not block; server_close will stop them.
        break


def test_active_apps_api_filters_process_and_export(test_env, monkeypatch) -> None:
    import csv
    import io
    import os
    from stillup.connections import AppNetworkUsage, NetworkActivitySnapshot, SocketConnectionDetail

    service, url, _, _ = test_env

    tcp_conn = SocketConnectionDetail(
        pid=101,
        process_name="chrome.exe",
        exe_path=r"C:\Program Files\Google\Chrome\chrome.exe",
        username="user",
        protocol="TCP",
        status="ESTABLISHED",
        local_ip="192.168.1.10",
        local_port=51234,
        remote_ip="1.1.1.1",
        remote_port=443,
        remote_hostname="one.one.one.one",
        service="HTTPS",
        direction="outbound",
        zone="wan",
        risk_level="normal",
        risk_reasons=[],
    )
    udp_flagged_conn = SocketConnectionDetail(
        pid=202,
        process_name="suspicious.exe",
        exe_path=r"C:\Temp\suspicious.exe",
        username="user",
        protocol="UDP",
        status="NONE",
        local_ip="0.0.0.0",
        local_port=4444,
        remote_ip="8.8.8.8",
        remote_port=4444,
        remote_hostname="dns.google",
        service="Flagged",
        direction="outbound",
        zone="wan",
        risk_level="high",
        risk_reasons=["temp_exec", "suspicious_port"],
    )
    tcp_listen_conn = SocketConnectionDetail(
        pid=101,
        process_name="chrome.exe",
        exe_path=r"C:\Program Files\Google\Chrome\chrome.exe",
        username="user",
        protocol="TCP",
        status="LISTEN",
        local_ip="127.0.0.1",
        local_port=9222,
        remote_ip=None,
        remote_port=None,
        remote_hostname=None,
        service="Port 9222",
        direction="listening",
        zone="listening",
        risk_level="normal",
        risk_reasons=[],
    )

    fake_snap = NetworkActivitySnapshot(
        timestamp_utc="2026-12-17T12:00:00+00:00",
        download_bps=12500.0,
        upload_bps=4200.0,
        total_active_connections=3,
        access_denied_count=0,
        apps=[
            AppNetworkUsage(
                pid=101,
                name="chrome.exe",
                established_count=1,
                total_connections=2,
                remote_endpoints=["1.1.1.1:443"],
                protocols=["TCP"],
                exe_path=r"C:\Program Files\Google\Chrome\chrome.exe",
                username="user",
                tcp_count=2,
                udp_count=0,
                listening_count=1,
                external_ip_count=1,
                local_ports=[9222, 51234],
                remote_ports=[443],
                services=["HTTPS"],
                risk_level="normal",
                risk_reasons=[],
                connections=[tcp_conn, tcp_listen_conn],
            ),
            AppNetworkUsage(
                pid=202,
                name="suspicious.exe",
                established_count=0,
                total_connections=1,
                remote_endpoints=["8.8.8.8:4444"],
                protocols=["UDP"],
                exe_path=r"C:\Temp\suspicious.exe",
                username="user",
                tcp_count=0,
                udp_count=1,
                listening_count=0,
                external_ip_count=1,
                local_ports=[4444],
                remote_ports=[4444],
                services=["Flagged"],
                risk_level="high",
                risk_reasons=["temp_exec", "suspicious_port"],
                connections=[udp_flagged_conn],
            ),
        ],
        tcp_total=2,
        udp_total=1,
        listening_total=1,
        external_ips_total=2,
        flagged_apps_count=1,
        connections=[tcp_conn, tcp_listen_conn, udp_flagged_conn],
    )

    monkeypatch.setattr("stillup.web_server.capture_snapshot", lambda *a, **kw: fake_snap)
    monkeypatch.setattr(
        service.bandwidth_sampler,
        "get_recent_events",
        lambda limit=100: [{"pid": 202, "process_name": "suspicious.exe", "remote_ip": "8.8.8.8"}],
    )

    # 1. Protocol TCP filter
    status, _, raw = _http_get(f"{url}/api/apps?protocol=TCP")
    assert status == 200
    tcp_data = json.loads(raw.decode("utf-8"))
    assert tcp_data["tcp_total"] == 2
    assert tcp_data["udp_total"] == 0
    assert all(c["protocol"] == "TCP" for c in tcp_data["connections"])
    assert len(tcp_data["apps"]) == 1
    assert tcp_data["apps"][0]["name"] == "chrome.exe"
    assert len(tcp_data["recent_events"]) == 1
    assert "throughput_history" in tcp_data

    # 2. Protocol UDP filter
    status, _, raw = _http_get(f"{url}/api/apps?protocol=UDP")
    assert status == 200
    udp_data = json.loads(raw.decode("utf-8"))
    assert udp_data["tcp_total"] == 0
    assert udp_data["udp_total"] == 1
    assert len(udp_data["connections"]) == 1
    assert udp_data["connections"][0]["process_name"] == "suspicious.exe"

    # 3. Risk FLAGGED filter
    status, _, raw = _http_get(f"{url}/api/apps?risk=FLAGGED")
    assert status == 200
    flagged_data = json.loads(raw.decode("utf-8"))
    assert flagged_data["flagged_apps_count"] == 1
    assert len(flagged_data["apps"]) == 1
    assert flagged_data["apps"][0]["pid"] == 202
    assert len(flagged_data["connections"]) == 1
    assert flagged_data["connections"][0]["risk_level"] == "high"

    # 4. State LISTEN filter
    status, _, raw = _http_get(f"{url}/api/apps?state=LISTEN")
    assert status == 200
    listen_data = json.loads(raw.decode("utf-8"))
    assert listen_data["listening_total"] == 1
    assert len(listen_data["connections"]) == 1
    assert listen_data["connections"][0]["status"] == "LISTEN"

    # Invalid protocol -> 400
    with pytest.raises(urllib.error.HTTPError) as bad_proto:
        urllib.request.urlopen(f"{url}/api/apps?protocol=ICMP", timeout=5.0)
    assert bad_proto.value.code == 400

    # 5. Process forensic detail endpoint
    cur_pid = os.getpid()
    status, _, raw = _http_get(f"{url}/api/apps/process/{cur_pid}")
    assert status == 200
    proc_detail = json.loads(raw.decode("utf-8"))
    assert proc_detail["pid"] == cur_pid
    assert proc_detail["name"]

    with pytest.raises(urllib.error.HTTPError) as bad_pid:
        urllib.request.urlopen(f"{url}/api/apps/process/not-a-pid", timeout=5.0)
    assert bad_pid.value.code == 400

    monkeypatch.setattr(
        "stillup.web_server.inspect_process_detail",
        lambda pid: {"pid": pid, "name": None, "connections": []},
    )
    with pytest.raises(urllib.error.HTTPError) as missing_pid:
        urllib.request.urlopen(f"{url}/api/apps/process/999999", timeout=5.0)
    assert missing_pid.value.code == 404

    # 6. Export CSV & JSON
    with urllib.request.urlopen(f"{url}/api/apps/export?format=csv&protocol=TCP", timeout=5.0) as resp:
        assert resp.status == 200
        assert "text/csv" in resp.headers.get("Content-Type", "")
        cd = resp.headers.get("Content-Disposition", "")
        assert "attachment;" in cd and "stillup_connections_" in cd and cd.endswith('.csv"')
        rows = list(csv.reader(io.StringIO(resp.read().decode("utf-8"))))
        assert rows[0] == [
            "process_name",
            "pid",
            "exe_path",
            "protocol",
            "status",
            "local_ip",
            "local_port",
            "remote_ip",
            "remote_port",
            "remote_hostname",
            "service",
            "direction",
            "zone",
            "risk_level",
            "risk_reasons",
        ]
        assert len(rows) == 3  # header + 2 TCP sockets

    with urllib.request.urlopen(f"{url}/api/apps/export?format=json&include_local=true", timeout=5.0) as resp:
        assert resp.status == 200
        assert "application/json" in resp.headers.get("Content-Type", "")
        cd = resp.headers.get("Content-Disposition", "")
        assert "attachment;" in cd and "stillup_connections_" in cd and cd.endswith('.json"')
        exported = json.loads(resp.read().decode("utf-8"))
        assert exported["count"] == 3
        assert len(exported["connections"]) == 3
        assert exported["connections"][2]["risk_reasons"] == ["temp_exec", "suspicious_port"]

