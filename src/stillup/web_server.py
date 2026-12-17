"""Local HTTP + SSE server and desktop app-window launcher for StillUp UI."""

from __future__ import annotations

import asyncio
import csv
import html
import inspect
import io
import ipaddress
import json
import os
import platform
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import webbrowser
from collections import OrderedDict
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from stillup import __author__, __version__
from stillup.alerts import send_test_alert
from stillup.config import config_from_dict, config_to_dict, parse_duration, save_config
from stillup.connections import capture_snapshot, get_interface_telemetry, inspect_process_detail
from stillup.diagnostics import (
    RoutePlotSession,
    iter_mtr,
    iter_traceroute,
    lookup_ip_rdap,
    run_bufferbloat_test,
    stream_ping,
    summarize_ping,
    validate_target,
)
from stillup.monitor import (
    MonitorService,
    serialize_apps_snapshot,
    serialize_incident,
    serialize_measurement,
)
from stillup.reporter import _aggregate_series, compute_summary
from stillup.storage import parse_iso_utc

def _resolve_web_dir() -> Path:
    """Resolve the bundled web UI directory for both editable and PyInstaller frozen builds."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        bundled = Path(meipass) / "stillup" / "web"
        if bundled.is_dir():
            return bundled
    return Path(__file__).resolve().parent / "web"


_WEB_DIR = _resolve_web_dir()
_ALLOWED_STATIC: dict[str, str] = {
    "styles.css": "text/css; charset=utf-8",
    "app.js": "application/javascript; charset=utf-8",
    "logo.png": "image/png",
    "favicon.ico": "image/x-icon",
}
_ALLOWED_REPORT_EXTS: dict[str, str] = {
    ".png": "image/png",
    ".html": "text/html; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
}
_MAX_JSON_BYTES = 64 * 1024


def _parse_bool_qs(qs: dict[str, list[str]], key: str, default: bool) -> bool:
    """Parse a boolean query-string parameter with a fallback default."""
    raw = qs.get(key)
    if not raw:
        return default
    return raw[0].strip().lower() in ("1", "true", "yes")


def _socket_matches_filters(
    conn: dict[str, Any],
    *,
    protocol: str,
    state: str,
    risk: str,
) -> bool:
    """Return True if a serialized socket detail matches protocol, state, and risk filters."""
    if protocol != "ALL" and str(conn.get("protocol", "")).upper() != protocol:
        return False
    if state != "ALL":
        status_u = str(conn.get("status", "")).upper()
        if state == "ESTABLISHED" and status_u != "ESTABLISHED":
            return False
        if state == "LISTEN" and status_u != "LISTEN":
            return False
        if state == "OTHER" and status_u in ("ESTABLISHED", "LISTEN"):
            return False
    if risk == "FLAGGED":
        if str(conn.get("risk_level", "normal")).lower() not in ("warn", "high"):
            return False
    return True


def _filter_apps_payload(
    payload: dict[str, Any],
    *,
    protocol: str,
    state: str,
    risk: str,
) -> dict[str, Any]:
    """Apply protocol, state, and risk filters to serialized apps and connections."""
    if protocol == "ALL" and state == "ALL" and risk == "ALL":
        return payload

    filtered_conns = [
        c
        for c in (payload.get("connections") or [])
        if _socket_matches_filters(c, protocol=protocol, state=state, risk=risk)
    ]

    filtered_apps: list[dict[str, Any]] = []
    for app in payload.get("apps") or []:
        app_risk = str(app.get("risk_level", "normal")).lower()
        app_conns = app.get("connections") or []
        ps_filtered = [
            c
            for c in app_conns
            if _socket_matches_filters(c, protocol=protocol, state=state, risk="ALL")
        ]
        if risk == "FLAGGED":
            flagged_ps = [
                c for c in ps_filtered if str(c.get("risk_level", "normal")).lower() in ("warn", "high")
            ]
            if app_risk not in ("warn", "high") and not flagged_ps:
                continue
            kept_conns = flagged_ps if flagged_ps else ps_filtered
            if not kept_conns and (protocol != "ALL" or state != "ALL"):
                continue
        else:
            if not ps_filtered:
                continue
            kept_conns = ps_filtered

        updated = dict(app)
        updated["connections"] = kept_conns
        updated["total_connections"] = len(kept_conns)
        updated["established_count"] = sum(
            1 for c in kept_conns if str(c.get("status", "")).upper() == "ESTABLISHED"
        )
        updated["tcp_count"] = sum(1 for c in kept_conns if str(c.get("protocol", "")).upper() == "TCP")
        updated["udp_count"] = sum(1 for c in kept_conns if str(c.get("protocol", "")).upper() == "UDP")
        updated["listening_count"] = sum(
            1 for c in kept_conns if str(c.get("status", "")).upper() == "LISTEN"
        )
        updated["external_ip_count"] = len(
            {
                c.get("remote_ip")
                for c in kept_conns
                if c.get("remote_ip") and c.get("zone") in ("wan", "cgnat")
            }
        )
        updated["protocols"] = sorted(
            {str(c.get("protocol", "")).upper() for c in kept_conns if c.get("protocol")}
        )
        filtered_apps.append(updated)

    result = dict(payload)
    result["connections"] = filtered_conns
    result["apps"] = filtered_apps
    result["total_active_connections"] = len(filtered_conns)
    result["tcp_total"] = sum(1 for c in filtered_conns if str(c.get("protocol", "")).upper() == "TCP")
    result["udp_total"] = sum(1 for c in filtered_conns if str(c.get("protocol", "")).upper() == "UDP")
    result["listening_total"] = sum(
        1 for c in filtered_conns if str(c.get("status", "")).upper() == "LISTEN"
    )
    result["external_ips_total"] = len(
        {
            c.get("remote_ip")
            for c in filtered_conns
            if c.get("remote_ip") and c.get("zone") in ("wan", "cgnat")
        }
    )
    result["flagged_apps_count"] = sum(
        1 for a in filtered_apps if str(a.get("risk_level", "normal")).lower() in ("warn", "high")
    )
    return result


class _RoutePlotManager:
    """Thread-safe manager for active RoutePlotSession instances and a completed LRU."""

    MAX_ACTIVE = 4
    MAX_COMPLETED = 8

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._active: dict[str, RoutePlotSession] = {}
        self._completed: OrderedDict[str, RoutePlotSession] = OrderedDict()

    def create_session(
        self,
        target: str,
        *,
        interval_sec: float = 2.5,
        max_hops: int = 0,
        stop_after_timeouts: int = 5,
        timeout_sec: float = 1.5,
        resolve_dns: bool = True,
        rediscover_every: int = 20,
    ) -> RoutePlotSession:
        with self._lock:
            if len(self._active) >= self.MAX_ACTIVE:
                raise RuntimeError(f"Maximum concurrent routeplot sessions ({self.MAX_ACTIVE}) reached.")
            session = RoutePlotSession(
                target=target,
                interval_sec=interval_sec,
                max_hops=max_hops,
                stop_after_timeouts=stop_after_timeouts,
                timeout_sec=timeout_sec,
                resolve_dns=resolve_dns,
                rediscover_every=rediscover_every,
            )
            self._active[session.session_id] = session
            return session

    def get_session(self, session_id: str) -> RoutePlotSession | None:
        with self._lock:
            session = self._active.get(session_id)
            if session is not None:
                return session
            session = self._completed.get(session_id)
            if session is not None:
                self._completed.move_to_end(session_id)
            return session

    def mark_completed(self, session_id: str) -> None:
        with self._lock:
            session = self._active.pop(session_id, None)
            if session is None:
                return
            self._completed[session_id] = session
            self._completed.move_to_end(session_id)
            while len(self._completed) > self.MAX_COMPLETED:
                self._completed.popitem(last=False)

    def stop_all(self) -> None:
        with self._lock:
            active_sessions = list(self._active.values())
        for session in active_sessions:
            session.stop()
            self.mark_completed(session.session_id)


class StillUpHTTPServer(ThreadingHTTPServer):
    """Threaded HTTP server carrying a reference to MonitorService."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(
        self,
        server_address: tuple[str, int],
        handler_cls: type[BaseHTTPRequestHandler],
        service: MonitorService,
    ) -> None:
        self.service = service
        self.routeplot_manager = _RoutePlotManager()
        super().__init__(server_address, handler_cls)

    def server_close(self) -> None:
        self.routeplot_manager.stop_all()
        super().server_close()

    def handle_error(self, request: object, client_address: object) -> None:
        import sys

        _, exc, _ = sys.exc_info()
        if isinstance(exc, (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)):
            return
        super().handle_error(request, client_address)


def _downsample_points(points: list[dict[str, Any]], max_points: int = 600) -> list[dict[str, Any]]:
    """Downsample time-series points to at most *max_points* while preserving outage gaps."""
    total = len(points)
    if total <= max_points:
        return points
    bucket_size = total / max_points
    sampled: list[dict[str, Any]] = []
    idx = 0.0
    while int(idx) < total and len(sampled) < max_points:
        start = int(idx)
        end = min(total, max(start + 1, int(idx + bucket_size)))
        chunk = points[start:end]
        # Preserve outage/unreachable points if any exist in this bucket.
        outage_pt = next((p for p in chunk if p["public_rtt"] is None), None)
        if outage_pt is not None:
            sampled.append(outage_pt)
        else:
            # Pick the point with the highest public RTT so latency spikes stay visible.
            peak_pt = max(chunk, key=lambda p: p["public_rtt"] or 0.0)
            sampled.append(peak_pt)
        idx += bucket_size
    return sampled


def _build_timeseries_payload(
    service: MonitorService,
    window: str,
    profile_id: str | None = None,
) -> dict[str, Any]:
    delta = parse_duration(window)
    end_dt = datetime.now(timezone.utc)
    start_dt = end_dt - delta

    measurements = service.storage.get_measurements(
        start_utc=start_dt.isoformat(),
        end_utc=end_dt.isoformat(),
        profile_id=profile_id,
    )
    incidents = service.storage.get_incidents(
        start_utc=start_dt.isoformat(),
        end_utc=end_dt.isoformat(),
        profile_id=profile_id,
    )

    timestamps, pub_rtts, pub_jitters, gw_rtts, pub_losses = _aggregate_series(measurements)
    points = [
        {
            "ts": ts.isoformat(),
            "public_rtt": round(pub_rtts[i], 2) if pub_rtts[i] is not None else None,
            "gateway_rtt": round(gw_rtts[i], 2) if gw_rtts[i] is not None else None,
            "jitter": round(pub_jitters[i], 2) if pub_jitters[i] is not None else None,
            "loss": round(pub_losses[i], 2),
        }
        for i, ts in enumerate(timestamps)
    ]
    points = _downsample_points(points, max_points=600)

    raw_per_target: dict[str, list[dict[str, Any]]] = {}
    for m in measurements:
        raw_per_target.setdefault(m.target, []).append(
            {
                "ts": m.timestamp_utc,
                "rtt": round(m.rtt_ms, 2) if m.rtt_ms is not None else None,
            }
        )
    per_target: dict[str, list[dict[str, Any]]] = {}
    for tgt, tpts in raw_per_target.items():
        if len(tpts) > 600:
            step = len(tpts) / 600
            per_target[tgt] = [tpts[int(i * step)] for i in range(600)]
        else:
            per_target[tgt] = tpts

    s = compute_summary(measurements, incidents, start_dt, end_dt)

    return {
        "window": window,
        "profile": profile_id or "all",
        "summary": {
            "start_utc": s.start_utc.isoformat(),
            "end_utc": s.end_utc.isoformat(),
            "total_cycles": s.total_cycles,
            "uptime_pct": s.uptime_pct,
            "avg_latency_ms": s.avg_latency_ms,
            "p95_latency_ms": s.p95_latency_ms,
            "avg_jitter_ms": s.avg_jitter_ms,
            "avg_loss_pct": s.avg_loss_pct,
            "total_incidents": s.total_incidents,
            "outage_count": s.outage_count,
            "isp_outage_count": s.isp_outage_count,
            "local_outage_count": s.local_outage_count,
            "degraded_count": s.degraded_count,
            "total_downtime_sec": s.total_downtime_sec,
        },
        "points": points,
        "per_target": per_target,
        "incidents": [serialize_incident(inc) for inc in incidents],
    }


def _scan_reports(reports_dir: Path) -> list[dict[str, Any]]:
    if not reports_dir.exists():
        return []
    grouped: dict[str, dict[str, Any]] = {}
    for entry in reports_dir.iterdir():
        if not entry.is_file():
            continue
        ext = entry.suffix.lower()
        if ext not in _ALLOWED_REPORT_EXTS:
            continue
        if not entry.stem.startswith("report_"):
            continue
        stat = entry.stat()
        bucket = grouped.setdefault(
            entry.stem,
            {
                "stem": entry.stem,
                "modified_utc": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
                "mtime": stat.st_mtime,
                "files": {},
                "total_bytes": 0,
            },
        )
        key = ext.lstrip(".")
        bucket["files"][key] = {
            "filename": entry.name,
            "url": f"/api/reports/file/{entry.name}",
            "bytes": stat.st_size,
        }
        bucket["total_bytes"] += stat.st_size
        if stat.st_mtime > bucket["mtime"]:
            bucket["mtime"] = stat.st_mtime
            bucket["modified_utc"] = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()

    items = sorted(grouped.values(), key=lambda x: (x["mtime"], x["stem"]), reverse=True)
    for item in items:
        item.pop("mtime", None)
    return items


class StillUpRequestHandler(BaseHTTPRequestHandler):
    """HTTP + SSE request handler for the StillUp local web UI."""

    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        # Silence stdlib stderr request logging to keep CLI output clean.
        return

    @property
    def service(self) -> MonitorService:
        return self.server.service  # type: ignore[attr-defined]

    @property
    def routeplot_manager(self) -> _RoutePlotManager:
        return self.server.routeplot_manager  # type: ignore[attr-defined]

    def _send_bytes(
        self,
        status: int,
        content_type: str,
        body: bytes,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self._send_bytes(status, "application/json; charset=utf-8", body)

    def _send_error_json(self, status: int, message: str) -> None:
        self._send_json(status, {"error": message})

    def _read_json_body(self) -> dict[str, Any]:
        raw_len = self.headers.get("Content-Length")
        if not raw_len:
            return {}
        try:
            length = int(raw_len)
        except ValueError as exc:
            raise ValueError("Invalid Content-Length header.") from exc
        if length < 0:
            raise ValueError("Invalid Content-Length header.")
        if length > _MAX_JSON_BYTES:
            raise OverflowError("Request payload too large.")
        raw = self.rfile.read(length) if length > 0 else b""
        if not raw.strip():
            return {}
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object.")
        return data

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            if path == "/":
                self._serve_web_file("index.html", "text/html; charset=utf-8")
                return
            if path == "/favicon.ico":
                self._serve_web_file("favicon.ico", "image/x-icon")
                return
            if path.startswith("/static/"):
                name = path[len("/static/") :]
                ctype = _ALLOWED_STATIC.get(name)
                if not ctype:
                    self._send_error_json(HTTPStatus.NOT_FOUND, "Static asset not found.")
                    return
                self._serve_web_file(name, ctype)
                return

            if path == "/api/stream":
                self._handle_sse_stream()
                return
            if path == "/api/bootstrap":
                self._handle_bootstrap()
                return
            if path == "/api/timeseries":
                window = (qs.get("window") or ["1h"])[0]
                profile = (qs.get("profile") or ["all"])[0].strip()
                self._send_json(HTTPStatus.OK, _build_timeseries_payload(self.service, window, profile_id=profile))
                return
            if path == "/api/analytics/heatmap":
                self._handle_heatmap(qs)
                return
            if path == "/api/reports/evidence":
                self._handle_evidence_report(qs)
                return
            if path == "/api/maintenance/stats":
                self._send_json(HTTPStatus.OK, self.service.storage.get_db_stats())
                return
            if path == "/api/maintenance/backup":
                self._handle_maintenance_backup()
                return
            if path == "/api/incidents":
                self._handle_incidents(qs)
                return
            if path.startswith("/api/incidents/") and path.endswith("/snapshots"):
                raw_id = path[len("/api/incidents/") : -len("/snapshots")].strip("/")
                try:
                    inc_id = int(raw_id)
                except ValueError as exc:
                    raise ValueError("Invalid incident ID.") from exc
                snapshots = self.service.storage.get_incident_snapshots(inc_id)
                self._send_json(HTTPStatus.OK, {"incident_id": inc_id, "snapshots": snapshots})
                return
            if path == "/api/logs":
                self._handle_logs(qs)
                return
            if path == "/api/apps":
                self._handle_apps(qs)
                return
            if path == "/api/apps/export":
                self._handle_apps_export(qs)
                return
            if path.startswith("/api/apps/process/"):
                raw_pid = path[len("/api/apps/process/") :].strip("/")
                self._handle_app_process(raw_pid)
                return
            if path == "/api/interface":
                self._send_json(HTTPStatus.OK, get_interface_telemetry())
                return
            if path == "/api/targets":
                self._handle_targets_list(qs)
                return
            if path == "/api/diagnostics/ping":
                self._handle_diag_ping(qs)
                return
            if path == "/api/diagnostics/traceroute":
                self._handle_diag_traceroute(qs)
                return
            if path == "/api/diagnostics/mtr":
                self._handle_diag_mtr(qs)
                return
            if path == "/api/diagnostics/bufferbloat":
                self._handle_diag_bufferbloat(qs)
                return
            if path == "/api/diagnostics/rdap":
                self._handle_diag_rdap(qs)
                return
            if path == "/api/diagnostics/routeplot":
                self._handle_diag_routeplot(qs)
                return
            if path.startswith("/api/diagnostics/routeplot/") and path.endswith("/export"):
                session_id = unquote(path[len("/api/diagnostics/routeplot/") : -len("/export")].strip("/"))
                self._handle_routeplot_export(session_id, qs)
                return
            if path == "/api/reports":
                reports = _scan_reports(Path(self.service.config.reports_dir))
                self._send_json(HTTPStatus.OK, {"reports": reports})
                return
            if path.startswith("/api/reports/file/"):
                filename = unquote(path[len("/api/reports/file/") :])
                self._handle_report_file(filename)
                return
            if path == "/api/export/csv":
                self._handle_export_csv(qs)
                return
            if path == "/api/config":
                self._send_json(HTTPStatus.OK, config_to_dict(self.service.config))
                return

            self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found.")
        except ValueError as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:
            self._send_error_json(HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            if path == "/api/monitor/start":
                self._read_json_body()
                self.service.start()
                self._send_json(HTTPStatus.OK, {"running": self.service.is_running})
                return
            if path == "/api/monitor/stop":
                self._read_json_body()
                self.service.stop()
                self._send_json(HTTPStatus.OK, {"running": self.service.is_running})
                return
            if path == "/api/monitor/probe":
                self._read_json_body()
                result = self.service.trigger_probe_now()
                self._send_json(HTTPStatus.OK, result)
                return
            if path == "/api/reports/generate":
                body = self._read_json_body()
                window = str(body.get("window", "24h"))
                demo = bool(body.get("demo", False))
                generated = self.service.generate_report_now(window=window, demo=demo)
                s = generated.summary
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "stem": generated.png_path.stem,
                        "png_url": f"/api/reports/file/{generated.png_path.name}",
                        "html_url": f"/api/reports/file/{generated.html_path.name}",
                        "md_url": f"/api/reports/file/{generated.markdown_path.name}",
                        "summary": {
                            "uptime_pct": s.uptime_pct,
                            "outage_count": s.outage_count,
                            "total_cycles": s.total_cycles,
                        },
                    },
                )
                return
            if path == "/api/config":
                body = self._read_json_body()
                new_cfg = config_from_dict(body, base=self.service.config)
                save_config(new_cfg, self.service.config_path)
                self.service.reload_config(new_cfg)
                self._send_json(HTTPStatus.OK, config_to_dict(new_cfg))
                return
            if path == "/api/maintenance/prune":
                self._read_json_body()
                deleted_m, deleted_i = self.service.prune_old_data()
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "deleted_measurements": deleted_m,
                        "deleted_incidents": deleted_i,
                    },
                )
                return
            if path == "/api/maintenance/vacuum":
                self._read_json_body()
                new_size = self.service.storage.vacuum()
                stats = self.service.storage.get_db_stats()
                self.service.record_log(
                    level="INFO",
                    category="SYSTEM",
                    status="VACUUM",
                    message=f"Database optimized (VACUUM); size={new_size} bytes",
                    details={"size_bytes": new_size},
                )
                self._send_json(HTTPStatus.OK, stats)
                return
            if path == "/api/alerts/test":
                self._read_json_body()
                result = send_test_alert(self.service.config)
                self.service.publish(
                    "alert",
                    {
                        "kind": "TEST",
                        "title": "StillUp Test Alert",
                        "message": "Test alert triggered from Settings",
                        "incident_id": None,
                        "severity": "INFO",
                    },
                )
                self.service.record_log(
                    level="INFO" if result["ok"] else "WARN",
                    category="SYSTEM",
                    status="TEST_ALERT",
                    message="Test alert triggered"
                    + (f" (webhook_sent={result['webhook_sent']})" if result["webhook_configured"] else ""),
                )
                self._send_json(HTTPStatus.OK, result)
                return
            if path == "/api/targets":
                self._handle_targets_create()
                return
            if path.startswith("/api/targets/") and path.endswith("/monitor"):
                self._read_json_body()
                raw_id = path[len("/api/targets/") : -len("/monitor")].strip("/")
                target_id = self._parse_int_id(raw_id, "target ID")
                self._handle_target_toggle_monitor(target_id)
                return
            if path.startswith("/api/diagnostics/routeplot/") and path.endswith("/control"):
                session_id = unquote(path[len("/api/diagnostics/routeplot/") : -len("/control")].strip("/"))
                self._handle_routeplot_control(session_id)
                return
            if path.startswith("/api/diagnostics/routeplot/") and path.endswith("/annotate"):
                session_id = unquote(path[len("/api/diagnostics/routeplot/") : -len("/annotate")].strip("/"))
                self._handle_routeplot_annotate(session_id)
                return

            self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found.")
        except OverflowError as exc:
            self._send_error_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, str(exc))
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:
            self._send_error_json(HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

    def do_PUT(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            if path.startswith("/api/targets/"):
                raw_id = path[len("/api/targets/") :].strip("/")
                target_id = self._parse_int_id(raw_id, "target ID")
                self._handle_targets_update(target_id)
                return

            self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found.")
        except OverflowError as exc:
            self._send_error_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, str(exc))
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:
            self._send_error_json(HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

    def do_DELETE(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            if path.startswith("/api/targets/"):
                raw_id = path[len("/api/targets/") :].strip("/")
                target_id = self._parse_int_id(raw_id, "target ID")
                self._handle_targets_delete(target_id)
                return

            self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found.")
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:
            self._send_error_json(HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

    def _serve_web_file(self, filename: str, content_type: str) -> None:
        target = _WEB_DIR / filename
        if not target.is_file():
            self._send_error_json(HTTPStatus.NOT_FOUND, f"Missing UI asset: {filename}")
            return
        self._send_bytes(HTTPStatus.OK, content_type, target.read_bytes())

    @staticmethod
    def _parse_int_id(raw: str, label: str = "ID") -> int:
        if not raw or "/" in raw:
            raise ValueError(f"Invalid {label}.")
        try:
            return int(raw)
        except ValueError as exc:
            raise ValueError(f"Invalid {label}.") from exc

    def _detected_gateway(self, latest: list[dict[str, Any]] | None = None) -> str | None:
        detected_gw = getattr(self.service.collector, "_cached_gateway", None)
        if not detected_gw:
            rows = latest if latest is not None else [serialize_measurement(m) for m in self.service.storage.get_latest_measurements()]
            gw_row = next((m for m in rows if m.get("target_type") == "gateway"), None)
            if gw_row:
                detected_gw = gw_row.get("target")
        return detected_gw

    def _handle_bootstrap(self) -> None:
        latest = [serialize_measurement(m) for m in self.service.storage.get_latest_measurements()]
        series_1h = _build_timeseries_payload(self.service, "1h")
        summary_24h = self.service.get_summary_dict("24h")
        incidents = [serialize_incident(i) for i in self.service.storage.get_incidents(limit=100)]
        logs = self.service.get_logs(limit=200)
        apps_snap = serialize_apps_snapshot(
            capture_snapshot(self.service.bandwidth_sampler, include_local=False, top=30)
        )
        reports = _scan_reports(Path(self.service.config.reports_dir))

        detected_gw = self._detected_gateway(latest)

        last_outcome = getattr(self.service, "_last_outcome", None)
        if isinstance(last_outcome, dict):
            dns_reachable = last_outcome.get("dns_reachable")
            dns_avg_rtt_ms = last_outcome.get("dns_avg_rtt_ms")
        else:
            dns_rows = [m for m in latest if m.get("target_type") == "dns"]
            if dns_rows:
                up_dns = [m for m in dns_rows if m.get("status") != "UNREACHABLE" and m.get("rtt_ms") is not None]
                dns_reachable = len(up_dns) > 0
                dns_avg_rtt_ms = (
                    round(sum(float(m["rtt_ms"]) for m in up_dns) / len(up_dns), 3) if up_dns else None
                )
            else:
                dns_reachable = None
                dns_avg_rtt_ms = None

        payload = {
            "version": __version__,
            "author": __author__,
            "detected_gateway": detected_gw,
            "current_profile": self.service.get_current_profile_id(),
            "profiles": self.service.storage.get_profiles(),
            **self.service.get_state_payload(),
            "dns_reachable": dns_reachable,
            "dns_avg_rtt_ms": dns_avg_rtt_ms,
            "interface_info": get_interface_telemetry(),
            "latest_targets": latest,
            "summary_24h": summary_24h,
            "series_1h": series_1h,
            "incidents": incidents,
            "logs": logs,
            "apps_snapshot": apps_snap,
            "throughput_history": self.service.get_throughput_history(),
            "reports": reports,
            "saved_targets": [asdict(t) for t in self.service.storage.list_saved_targets()],
            "recent_targets": self.service.storage.get_recent_targets(),
        }
        self._send_json(HTTPStatus.OK, payload)

    def _handle_targets_list(self, qs: dict[str, list[str]]) -> None:
        category = (qs.get("category") or [""])[0].strip() or None
        saved = [asdict(t) for t in self.service.storage.list_saved_targets(category=category)]
        recent = self.service.storage.get_recent_targets()
        self._send_json(
            HTTPStatus.OK,
            {
                "saved": saved,
                "recent": recent,
                "monitored": list(self.service.config.public_targets),
                "gateway": self._detected_gateway(),
            },
        )

    def _handle_targets_create(self) -> None:
        body = self._read_json_body()
        address = validate_target(str(body.get("address", "")))
        label = str(body.get("label", ""))
        category = str(body.get("category", "general"))
        notes = str(body.get("notes", ""))
        pinned = bool(body.get("pinned", False))
        saved = self.service.storage.upsert_saved_target(
            address=address,
            label=label,
            category=category,
            notes=notes,
            pinned=pinned,
        )
        self._send_json(HTTPStatus.OK, {"target": asdict(saved)})

    def _handle_targets_update(self, target_id: int) -> None:
        body = self._read_json_body()
        address = validate_target(str(body["address"])) if "address" in body and body["address"] is not None else None
        label = str(body["label"]) if "label" in body and body["label"] is not None else None
        category = str(body["category"]) if "category" in body and body["category"] is not None else None
        notes = str(body["notes"]) if "notes" in body and body["notes"] is not None else None
        pinned = bool(body["pinned"]) if "pinned" in body and body["pinned"] is not None else None

        updated = self.service.storage.update_saved_target(
            target_id,
            address=address,
            label=label,
            category=category,
            notes=notes,
            pinned=pinned,
        )
        if updated is None:
            self._send_error_json(HTTPStatus.NOT_FOUND, "Target not found.")
            return
        self._send_json(HTTPStatus.OK, {"target": asdict(updated)})

    def _handle_targets_delete(self, target_id: int) -> None:
        deleted = self.service.storage.delete_saved_target(target_id)
        if not deleted:
            self._send_error_json(HTTPStatus.NOT_FOUND, "Target not found.")
            return
        self._send_json(HTTPStatus.OK, {"deleted": True, "id": target_id})

    def _handle_target_toggle_monitor(self, target_id: int) -> None:
        target = self.service.storage.get_saved_target(target_id)
        if target is None:
            self._send_error_json(HTTPStatus.NOT_FOUND, "Target not found.")
            return

        addr = target.address
        current = list(self.service.config.public_targets)
        if addr in current:
            if len(current) <= 1:
                raise ValueError("At least one monitored target must remain.")
            new_targets = [t for t in current if t != addr]
            monitored = False
        else:
            new_targets = [*current, addr]
            monitored = True

        new_cfg = config_from_dict({"public_targets": new_targets}, base=self.service.config)
        save_config(new_cfg, self.service.config_path)
        self.service.reload_config(new_cfg)
        self._send_json(
            HTTPStatus.OK,
            {
                "monitored": monitored,
                "public_targets": list(new_cfg.public_targets),
            },
        )

    def _handle_incidents(self, qs: dict[str, list[str]]) -> None:
        window = (qs.get("window") or ["24h"])[0].strip().lower()
        inc_type = (qs.get("type") or ["ALL"])[0].strip().upper()
        if window == "all":
            rows = self.service.storage.get_incidents(limit=500)
        else:
            delta = parse_duration(window)
            end_dt = datetime.now(timezone.utc)
            start_dt = end_dt - delta
            rows = self.service.storage.get_incidents(
                start_utc=start_dt.isoformat(),
                end_utc=end_dt.isoformat(),
            )
        if inc_type != "ALL":
            rows = [r for r in rows if r.incident_type.upper() == inc_type]
        rows = sorted(rows, key=lambda r: (r.started_at, r.id or 0), reverse=True)
        self._send_json(
            HTTPStatus.OK,
            {
                "window": window,
                "incidents": [serialize_incident(r) for r in rows],
            },
        )

    def _handle_logs(self, qs: dict[str, list[str]]) -> None:
        limit = int((qs.get("limit") or ["200"])[0])
        level = (qs.get("level") or ["ALL"])[0]
        category = (qs.get("category") or ["ALL"])[0]
        q = (qs.get("q") or [""])[0]
        logs = self.service.get_logs(limit=limit, level=level, category=category, query=q)
        self._send_json(HTTPStatus.OK, {"logs": logs})

    def _handle_apps(self, qs: dict[str, list[str]]) -> None:
        include_local = _parse_bool_qs(qs, "include_local", False)
        resolve_dns = _parse_bool_qs(qs, "resolve_dns", True)
        protocol = (qs.get("protocol") or ["ALL"])[0].strip().upper()
        if protocol not in ("ALL", "TCP", "UDP"):
            raise ValueError("protocol must be ALL, TCP, or UDP.")
        state = (qs.get("state") or ["ALL"])[0].strip().upper()
        if state not in ("ALL", "ESTABLISHED", "LISTEN", "OTHER"):
            raise ValueError("state must be ALL, ESTABLISHED, LISTEN, or OTHER.")
        risk = (qs.get("risk") or ["ALL"])[0].strip().upper()
        if risk not in ("ALL", "FLAGGED"):
            raise ValueError("risk must be ALL or FLAGGED.")
        top = max(1, min(200, int((qs.get("top") or ["50"])[0])))

        snap = capture_snapshot(
            self.service.bandwidth_sampler,
            include_local=include_local,
            top=top,
            resolve_dns=resolve_dns,
        )
        payload = serialize_apps_snapshot(snap)
        payload = _filter_apps_payload(payload, protocol=protocol, state=state, risk=risk)
        payload["recent_events"] = self.service.bandwidth_sampler.get_recent_events()
        payload["throughput_history"] = self.service.get_throughput_history()
        self._send_json(HTTPStatus.OK, payload)

    def _handle_app_process(self, raw_pid: str) -> None:
        try:
            pid = int(raw_pid)
        except ValueError as exc:
            raise ValueError("Invalid process ID.") from exc
        if pid <= 0:
            raise ValueError("Invalid process ID.")

        detail = inspect_process_detail(pid)
        if not detail.get("name") and not detail.get("connections"):
            self._send_error_json(HTTPStatus.NOT_FOUND, f"Process {pid} not found.")
            return
        self._send_json(HTTPStatus.OK, detail)

    def _handle_apps_export(self, qs: dict[str, list[str]]) -> None:
        fmt = (qs.get("format") or ["csv"])[0].strip().lower()
        if fmt not in ("csv", "json"):
            raise ValueError("format must be 'csv' or 'json'.")
        include_local = _parse_bool_qs(qs, "include_local", False)
        protocol = (qs.get("protocol") or ["ALL"])[0].strip().upper()
        if protocol not in ("ALL", "TCP", "UDP"):
            raise ValueError("protocol must be ALL, TCP, or UDP.")

        snap = capture_snapshot(
            self.service.bandwidth_sampler,
            include_local=include_local,
            top=200,
            resolve_dns=True,
        )
        payload = serialize_apps_snapshot(snap)
        conns = payload.get("connections", [])
        if protocol != "ALL":
            conns = [c for c in conns if str(c.get("protocol", "")).upper() == protocol]

        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H%M%S")
        fields = (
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
        )

        if fmt == "csv":
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(fields)
            for c in conns:
                reasons = c.get("risk_reasons") or []
                reasons_str = "; ".join(str(r) for r in reasons) if isinstance(reasons, list) else str(reasons)
                writer.writerow([
                    c.get("process_name"),
                    c.get("pid"),
                    c.get("exe_path"),
                    c.get("protocol"),
                    c.get("status"),
                    c.get("local_ip"),
                    c.get("local_port"),
                    c.get("remote_ip"),
                    c.get("remote_port"),
                    c.get("remote_hostname"),
                    c.get("service"),
                    c.get("direction"),
                    c.get("zone"),
                    c.get("risk_level"),
                    reasons_str,
                ])
            body = buf.getvalue().encode("utf-8")
            self._send_bytes(
                HTTPStatus.OK,
                "text/csv; charset=utf-8",
                body,
                extra_headers={
                    "Content-Disposition": f'attachment; filename="stillup_connections_{stamp}.csv"',
                },
            )
            return

        rows = [{field: c.get(field) for field in fields} for c in conns]
        body = json.dumps(
            {
                "timestamp_utc": payload.get("timestamp_utc"),
                "protocol": protocol,
                "include_local": include_local,
                "count": len(rows),
                "connections": rows,
            },
            indent=2,
        ).encode("utf-8")
        self._send_bytes(
            HTTPStatus.OK,
            "application/json; charset=utf-8",
            body,
            extra_headers={
                "Content-Disposition": f'attachment; filename="stillup_connections_{stamp}.json"',
            },
        )

    def _handle_report_file(self, filename: str) -> None:
        if not filename or "/" in filename or "\\" in filename or ".." in filename:
            self._send_error_json(HTTPStatus.BAD_REQUEST, "Invalid report filename.")
            return
        ext = Path(filename).suffix.lower()
        content_type = _ALLOWED_REPORT_EXTS.get(ext)
        if not content_type:
            self._send_error_json(HTTPStatus.BAD_REQUEST, "Unsupported report file type.")
            return

        reports_root = Path(self.service.config.reports_dir).resolve()
        candidate = (reports_root / filename).resolve()
        if not candidate.is_relative_to(reports_root) or not candidate.is_file():
            self._send_error_json(HTTPStatus.NOT_FOUND, "Report file not found.")
            return

        self._send_bytes(HTTPStatus.OK, content_type, candidate.read_bytes())

    def _handle_export_csv(self, qs: dict[str, list[str]]) -> None:
        window = (qs.get("window") or ["24h"])[0]
        kind = (qs.get("type") or ["measurements"])[0].strip().lower()
        if kind not in ("measurements", "incidents"):
            raise ValueError("type must be 'measurements' or 'incidents'.")

        delta = parse_duration(window)
        end_dt = datetime.now(timezone.utc)
        start_dt = end_dt - delta
        stamp = end_dt.strftime("%Y-%m-%d_%H%M")

        buf = io.StringIO()
        writer = csv.writer(buf)
        if kind == "measurements":
            rows = self.service.storage.get_measurements(
                start_utc=start_dt.isoformat(),
                end_utc=end_dt.isoformat(),
            )
            writer.writerow(
                ["id", "timestamp_utc", "target", "target_type", "rtt_ms", "jitter_ms", "packet_loss_pct", "status"]
            )
            for m in rows:
                writer.writerow(
                    [m.id, m.timestamp_utc, m.target, m.target_type, m.rtt_ms, m.jitter_ms, m.packet_loss_pct, m.status]
                )
        else:
            rows = self.service.storage.get_incidents(
                start_utc=start_dt.isoformat(),
                end_utc=end_dt.isoformat(),
            )
            writer.writerow(
                ["id", "started_at", "ended_at", "duration_sec", "incident_type", "max_rtt_ms", "avg_loss_pct", "resolved"]
            )
            for inc in rows:
                writer.writerow(
                    [
                        inc.id,
                        inc.started_at,
                        inc.ended_at,
                        inc.duration_sec,
                        inc.incident_type,
                        inc.max_rtt_ms,
                        inc.avg_loss_pct,
                        inc.resolved,
                    ]
                )

        body = buf.getvalue().encode("utf-8")
        self._send_bytes(
            HTTPStatus.OK,
            "text/csv; charset=utf-8",
            body,
            extra_headers={
                "Content-Disposition": f'attachment; filename="stillup_{kind}_{stamp}.csv"',
            },
        )

    def _handle_maintenance_backup(self) -> None:
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H%M%S")
        with tempfile.NamedTemporaryFile(prefix="stillup_backup_", suffix=".db", delete=False) as tf:
            tmp_path = Path(tf.name)
        try:
            self.service.storage.backup_to(tmp_path)
            data = tmp_path.read_bytes()
            self._send_bytes(
                HTTPStatus.OK,
                "application/octet-stream",
                data,
                extra_headers={
                    "Content-Disposition": f'attachment; filename="stillup_backup_{stamp}.db"',
                },
            )
        finally:
            tmp_path.unlink(missing_ok=True)

    def _handle_sse_stream(self) -> None:
        sub_queue = self.service.subscribe()
        try:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()

            self._write_sse_event("state", self.service.get_state_payload())

            while True:
                try:
                    item = sub_queue.get(timeout=15.0)
                except queue.Empty:
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
                    continue

                if item is None:
                    break
                event_name, payload = item
                self._write_sse_event(event_name, payload)
        except (BrokenPipeError, ConnectionResetError, OSError):
            return
        finally:
            self.service.unsubscribe(sub_queue)

    def _write_sse_event(self, event_name: str, payload: dict[str, Any]) -> None:
        encoded = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        chunk = f"event: {event_name}\ndata: ".encode("utf-8") + encoded + b"\n\n"
        self.wfile.write(chunk)
        self.wfile.flush()

    def _begin_sse_headers(self, keep_alive: bool = True) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive" if keep_alive else "close")
        self.send_header("X-Accel-Buffering", "no")
        if not keep_alive:
            self.close_connection = True
        self.end_headers()

    def _handle_diag_ping(self, qs: dict[str, list[str]]) -> None:
        raw_target = (qs.get("target") or [""])[0]
        target = validate_target(raw_target)
        count = max(1, min(50, int((qs.get("count") or ["4"])[0])))
        timeout = max(0.2, min(10.0, float((qs.get("timeout") or ["2.0"])[0])))

        self._begin_sse_headers(keep_alive=False)
        self._write_sse_event("start", {"target": target, "count": count, "timeout_sec": timeout})

        samples = []

        async def _stream() -> None:
            async for sample in stream_ping(target, count=count, timeout_sec=timeout, interval_sec=0.45):
                samples.append(sample)
                self._write_sse_event("sample", asdict(sample))

        try:
            asyncio.run(_stream())
            summary = summarize_ping(target, samples)
            self._write_sse_event("done", asdict(summary))
            avg_str = f"{summary.avg_ms:.1f}ms" if summary.avg_ms is not None else "N/A"
            self.service.record_log(
                level="OK" if summary.loss_pct < 100.0 else "ERROR",
                category="DIAG",
                status="PING",
                message=f"Ping {target}: {summary.received}/{summary.sent} ok, loss={summary.loss_pct:.1f}%, avg={avg_str}",
            )
        except (BrokenPipeError, ConnectionResetError, OSError):
            return

    def _handle_diag_traceroute(self, qs: dict[str, list[str]]) -> None:
        raw_target = (qs.get("target") or [""])[0]
        target = validate_target(raw_target)
        raw_max_hops = int((qs.get("max_hops") or ["0"])[0])
        max_hops = 0 if raw_max_hops <= 0 else min(255, raw_max_hops)
        timeout = max(0.2, min(10.0, float((qs.get("timeout") or ["2.0"])[0])))
        resolve_dns = (qs.get("resolve") or ["false"])[0].strip().lower() in ("1", "true", "yes")
        stop_after_timeouts = max(0, min(50, int((qs.get("stop_after_timeouts") or ["5"])[0])))

        self.service.storage.record_target_usage(target)
        self._begin_sse_headers(keep_alive=False)
        self._write_sse_event(
            "start",
            {
                "target": target,
                "max_hops": max_hops,
                "timeout_sec": timeout,
                "stop_after_timeouts": stop_after_timeouts,
            },
        )

        cancel_ev = threading.Event()
        total_hops = 0
        reached = False
        try:
            kwargs: dict[str, Any] = {
                "max_hops": max_hops,
                "timeout_sec": timeout,
                "resolve_dns": resolve_dns,
                "cancel_event": cancel_ev,
            }
            if "stop_after_timeouts" in inspect.signature(iter_traceroute).parameters:
                kwargs["stop_after_timeouts"] = stop_after_timeouts
            for hop in iter_traceroute(target, **kwargs):
                total_hops += 1
                if hop.ip == target:
                    reached = True
                self._write_sse_event("hop", asdict(hop))

            self._write_sse_event("done", {"target": target, "total_hops": total_hops, "reached": reached})
            self.service.record_log(
                level="INFO",
                category="DIAG",
                status="TRACEROUTE",
                message=f"Traceroute {target}: {total_hops} hop(s) traced",
            )
        except (BrokenPipeError, ConnectionResetError, OSError):
            cancel_ev.set()
            return
        finally:
            cancel_ev.set()

    def _handle_diag_mtr(self, qs: dict[str, list[str]]) -> None:
        raw_target = (qs.get("target") or [""])[0]
        target = validate_target(raw_target)
        cycles = max(1, min(20, int((qs.get("cycles") or ["5"])[0])))
        raw_max_hops = int((qs.get("max_hops") or ["0"])[0])
        max_hops = 0 if raw_max_hops <= 0 else min(255, raw_max_hops)
        timeout = max(0.2, min(10.0, float((qs.get("timeout") or ["1.5"])[0])))
        stop_after_timeouts = max(0, min(50, int((qs.get("stop_after_timeouts") or ["5"])[0])))

        self.service.storage.record_target_usage(target)
        self._begin_sse_headers(keep_alive=False)
        self._write_sse_event(
            "start",
            {
                "target": target,
                "cycles": cycles,
                "max_hops": max_hops,
                "timeout_sec": timeout,
                "stop_after_timeouts": stop_after_timeouts,
            },
        )

        cancel_ev = threading.Event()
        last_update: dict[str, Any] = {"cycle": 0, "total_cycles": cycles, "hops": []}
        try:
            kwargs: dict[str, Any] = {
                "cycles": cycles,
                "max_hops": max_hops,
                "timeout_sec": timeout,
                "cancel_event": cancel_ev,
            }
            if "stop_after_timeouts" in inspect.signature(iter_mtr).parameters:
                kwargs["stop_after_timeouts"] = stop_after_timeouts
            for update in iter_mtr(target, **kwargs):
                last_update = update
                self._write_sse_event("update", update)

            self._write_sse_event(
                "done",
                {
                    "target": target,
                    "cycles": last_update.get("cycle", 0),
                    "total_cycles": cycles,
                    "hops": last_update.get("hops", []),
                },
            )
            self.service.record_log(
                level="INFO",
                category="DIAG",
                status="MTR",
                message=f"MTR {target}: {last_update.get('cycle', 0)}/{cycles} cycles, {len(last_update.get('hops', []))} hops",
            )
        except (BrokenPipeError, ConnectionResetError, OSError):
            cancel_ev.set()
            return
        finally:
            cancel_ev.set()

    def _handle_diag_rdap(self, qs: dict[str, list[str]]) -> None:
        raw_ip = (qs.get("ip") or [""])[0].strip()
        if not raw_ip:
            raise ValueError("ip query parameter is required.")
        ip = str(ipaddress.ip_address(raw_ip))
        self._send_json(HTTPStatus.OK, lookup_ip_rdap(ip))

    def _handle_diag_routeplot(self, qs: dict[str, list[str]]) -> None:
        raw_target = (qs.get("target") or [""])[0]
        target = validate_target(raw_target)
        interval = max(0.5, min(60.0, float((qs.get("interval") or ["2.5"])[0])))
        raw_max_hops = int((qs.get("max_hops") or ["0"])[0])
        max_hops = 0 if raw_max_hops <= 0 else min(255, raw_max_hops)
        stop_after_timeouts = max(0, min(50, int((qs.get("stop_after_timeouts") or ["5"])[0])))
        resolve_dns = (qs.get("resolve") or ["true"])[0].strip().lower() in ("1", "true", "yes")
        timeout_sec = max(0.2, min(10.0, float((qs.get("timeout") or ["1.5"])[0])))
        rediscover_every = max(0, int((qs.get("rediscover_every") or ["20"])[0]))

        try:
            session = self.routeplot_manager.create_session(
                target,
                interval_sec=interval,
                max_hops=max_hops,
                stop_after_timeouts=stop_after_timeouts,
                timeout_sec=timeout_sec,
                resolve_dns=resolve_dns,
                rediscover_every=rediscover_every,
            )
        except RuntimeError as exc:
            self._send_error_json(HTTPStatus.TOO_MANY_REQUESTS, str(exc))
            return

        self.service.storage.record_target_usage(target)
        self._begin_sse_headers(keep_alive=False)
        try:
            for ev_name, payload in session.run_events():
                self._write_sse_event(ev_name, payload)
        except (BrokenPipeError, ConnectionResetError, OSError):
            session.stop()
            return
        finally:
            session.stop()
            self.routeplot_manager.mark_completed(session.session_id)

    def _handle_routeplot_control(self, session_id: str) -> None:
        session = self.routeplot_manager.get_session(session_id)
        if session is None:
            self._send_error_json(HTTPStatus.NOT_FOUND, "RoutePlot session not found.")
            return

        body = self._read_json_body()
        action = str(body.get("action", "")).strip().lower()
        if action == "pause":
            session.pause()
        elif action == "resume":
            session.resume()
        elif action == "reset":
            session.reset()
        elif action == "rediscover":
            session.request_rediscover()
        elif action == "stop":
            session.stop()
        elif action == "interval":
            if "interval_sec" not in body or body["interval_sec"] is None:
                raise ValueError("interval_sec is required for interval action.")
            session.set_interval(float(body["interval_sec"]))
        else:
            raise ValueError(f"Unsupported routeplot control action: {action}")

        self._send_json(
            HTTPStatus.OK,
            {
                "ok": True,
                "session_id": session_id,
                "action": action,
                "interval_sec": session.interval_sec,
            },
        )

    def _handle_routeplot_annotate(self, session_id: str) -> None:
        session = self.routeplot_manager.get_session(session_id)
        if session is None:
            self._send_error_json(HTTPStatus.NOT_FOUND, "RoutePlot session not found.")
            return

        body = self._read_json_body()
        text = str(body.get("text", ""))
        raw_hop = body.get("hop")
        hop = int(raw_hop) if raw_hop is not None else None
        raw_ts = body.get("timestamp_utc")
        timestamp_utc = str(raw_ts) if raw_ts is not None else None
        annotation = session.add_annotation(text=text, hop=hop, timestamp_utc=timestamp_utc)
        self._send_json(HTTPStatus.OK, {"annotation": annotation})

    def _handle_routeplot_export(self, session_id: str, qs: dict[str, list[str]]) -> None:
        session = self.routeplot_manager.get_session(session_id)
        if session is None:
            self._send_error_json(HTTPStatus.NOT_FOUND, "RoutePlot session not found.")
            return

        fmt = (qs.get("format") or ["csv"])[0].strip().lower()
        if fmt == "csv":
            body = session.export_csv().encode("utf-8")
            self._send_bytes(
                HTTPStatus.OK,
                "text/csv; charset=utf-8",
                body,
                extra_headers={
                    "Content-Disposition": f'attachment; filename="routeplot_{session_id}.csv"',
                },
            )
            return
        if fmt == "json":
            body = json.dumps(session.get_snapshot(), indent=2).encode("utf-8")
            self._send_bytes(
                HTTPStatus.OK,
                "application/json; charset=utf-8",
                body,
                extra_headers={
                    "Content-Disposition": f'attachment; filename="routeplot_{session_id}.json"',
                },
            )
            return
        raise ValueError("format must be 'csv' or 'json'.")

    def _handle_diag_bufferbloat(self, qs: dict[str, list[str]]) -> None:
        raw_target = (qs.get("target") or ["1.1.1.1"])[0]
        target = validate_target(raw_target)
        duration = max(3.0, min(25.0, float((qs.get("duration") or ["10.0"])[0])))
        idle_sec = 5.0 if duration >= 5.0 else max(1.0, round(duration * 0.5, 2))

        self._begin_sse_headers(keep_alive=False)
        self._write_sse_event("start", {"target": target, "duration_sec": duration, "idle_sec": idle_sec})

        cancel_ev = threading.Event()
        try:
            for item in run_bufferbloat_test(
                target=target,
                cancel_event=cancel_ev,
                duration_sec=duration,
                idle_sec=idle_sec,
            ):
                ev_type = item.get("event", "phase")
                payload = {k: v for k, v in item.items() if k != "event"}
                if ev_type == "done":
                    self._write_sse_event("done", payload)
                    grade = payload.get("grade", "N/A")
                    delta_ms = payload.get("delta_ms")
                    dl = payload.get("download_mbps")
                    ul = payload.get("upload_mbps")
                    self.service.record_log(
                        level="OK" if grade in ("A+", "A", "B") else "WARN",
                        category="DIAG",
                        status="BUFFERBLOAT",
                        message=f"Bufferbloat {target}: grade={grade}, delta=+{delta_ms}ms, dl={dl}Mbps, ul={ul}Mbps",
                    )
                elif ev_type == "sample":
                    self._write_sse_event("sample", payload)
                else:
                    self._write_sse_event("phase", payload)
        except (BrokenPipeError, ConnectionResetError, OSError):
            cancel_ev.set()
            return
        finally:
            cancel_ev.set()

    def _handle_heatmap(self, qs: dict[str, list[str]]) -> None:
        days = max(1, min(90, int((qs.get("days") or ["7"])[0])))
        profile = (qs.get("profile") or ["all"])[0].strip()
        end_dt = datetime.now(timezone.utc)
        start_dt = end_dt - timedelta(days=days)

        measurements = self.service.storage.get_measurements(
            start_utc=start_dt.isoformat(),
            end_utc=end_dt.isoformat(),
            target_type="public",
            profile_id=profile,
        )
        incidents = self.service.storage.get_incidents(
            start_utc=start_dt.isoformat(),
            end_utc=end_dt.isoformat(),
            profile_id=profile,
        )
        summary = compute_summary(measurements, incidents, start_dt, end_dt)

        buckets: dict[tuple[int, int], list[tuple[float | None, float]]] = {}
        for m in measurements:
            dt = parse_iso_utc(m.timestamp_utc)
            buckets.setdefault((dt.weekday(), dt.hour), []).append((m.rtt_ms, m.packet_loss_pct))

        grid: list[dict[str, Any]] = []
        for dow in range(7):
            for hour in range(24):
                items = buckets.get((dow, hour), [])
                count = len(items)
                if count > 0:
                    rtts = [r for r, _ in items if r is not None]
                    avg_rtt = round(sum(rtts) / len(rtts), 2) if rtts else None
                    avg_loss = round(sum(l for _, l in items) / count, 2)
                else:
                    avg_rtt = None
                    avg_loss = None
                grid.append(
                    {
                        "day_of_week": dow,
                        "hour": hour,
                        "avg_rtt_ms": avg_rtt,
                        "avg_loss_pct": avg_loss,
                        "sample_count": count,
                    }
                )

        self._send_json(
            HTTPStatus.OK,
            {
                "days": days,
                "profile": profile,
                "sla_target_pct": self.service.config.sla_target_pct,
                "sla_actual_pct": summary.uptime_pct,
                "grid": grid,
            },
        )

    def _handle_evidence_report(self, qs: dict[str, list[str]]) -> None:
        window = (qs.get("window") or ["7d"])[0].strip()
        lang = (qs.get("lang") or ["en"])[0].strip().lower()
        if lang not in ("tr", "en"):
            lang = "en"
        profile = (qs.get("profile") or ["all"])[0].strip()

        delta = parse_duration(window)
        end_dt = datetime.now(timezone.utc)
        start_dt = end_dt - delta

        measurements = self.service.storage.get_measurements(
            start_utc=start_dt.isoformat(),
            end_utc=end_dt.isoformat(),
            profile_id=profile,
        )
        incidents = self.service.storage.get_incidents(
            start_utc=start_dt.isoformat(),
            end_utc=end_dt.isoformat(),
            profile_id=profile,
        )
        summary = compute_summary(measurements, incidents, start_dt, end_dt)
        sla_target = self.service.config.sla_target_pct
        sla_met = summary.uptime_pct >= sla_target

        pub_rtts = sorted(
            float(m.rtt_ms)
            for m in measurements
            if m.target_type == "public" and m.rtt_ms is not None
        )
        p99_ms: float | None = None
        if pub_rtts:
            idx = min(len(pub_rtts) - 1, max(0, int(0.99 * (len(pub_rtts) - 1))))
            p99_ms = round(pub_rtts[idx], 2)

        hourly: dict[str, list[tuple[float | None, float]]] = {}
        for m in measurements:
            if m.target_type != "public":
                continue
            dt = parse_iso_utc(m.timestamp_utc)
            key = dt.strftime("%Y-%m-%d %H:00 UTC")
            hourly.setdefault(key, []).append((m.rtt_ms, m.packet_loss_pct))

        peak_hours = []
        for hkey, items in hourly.items():
            rtts = [r for r, _ in items if r is not None]
            avg_r = round(sum(rtts) / len(rtts), 2) if rtts else 0.0
            avg_l = round(sum(l for _, l in items) / len(items), 2)
            peak_hours.append((hkey, avg_r, avg_l, len(items)))
        peak_hours.sort(key=lambda x: (x[2], x[1]), reverse=True)
        peak_hours = peak_hours[:5]

        tr = lang == "tr"
        t = {
            "title": "ISS Kanit Paketi / Baglanti Kalite Raporu" if tr else "ISP Evidence Pack / Connectivity SLA Report",
            "print_btn": "Yazdir / PDF Olarak Kaydet" if tr else "Print / Save as PDF",
            "window": "Pencere" if tr else "Window",
            "profile": "Ag Profili" if tr else "Network Profile",
            "generated": "Olusturulma (UTC)" if tr else "Generated (UTC)",
            "sla_target": "SLA Hedefi" if tr else "SLA Target",
            "sla_actual": "Gerceklesen Calisma" if tr else "Actual Uptime",
            "sla_status": ("SLA SAGLANDI" if sla_met else "SLA IHLALI") if tr else ("SLA MET" if sla_met else "SLA BREACH"),
            "p95": "P95 Gecikme" if tr else "P95 Latency",
            "p99": "P99 Gecikme" if tr else "P99 Latency",
            "loss": "Ort. Kayip" if tr else "Avg Loss",
            "downtime": "Toplam Kesinti" if tr else "Total Downtime",
            "incidents_h": "Kesinti Zaman Cizelgesi" if tr else "Outage & Incident Timeline",
            "no_inc": "Bu pencerede kayitli kesinti yok." if tr else "No incidents recorded in this window.",
            "peaks_h": "Saatlik Zirve Gecikme / Kayip Ozeti" if tr else "Hourly Peak Latency & Loss Summary",
            "no_peaks": "Saatlik ornek yok." if tr else "No hourly samples available.",
            "snaps_h": "Otomatik Yakalanan Tani Anlik Goruntuleri" if tr else "Captured Auto-Diagnostic Incident Snapshots",
        }

        inc_rows_html = ""
        snaps_html = ""
        for inc in incidents:
            dur_s = f"{inc.duration_sec:.1f}s" if inc.duration_sec is not None else ("Aktif" if tr else "Active")
            rtt_s = f"{inc.max_rtt_ms:.1f} ms" if inc.max_rtt_ms is not None else "—"
            itype = html.escape(inc.incident_type)
            inc_rows_html += (
                f"<tr><td class='mono'>#{inc.id}</td>"
                f"<td><span class='badge badge-{itype}'>{itype}</span></td>"
                f"<td class='mono'>{html.escape(inc.started_at[:19].replace('T', ' '))}</td>"
                f"<td class='mono'>{html.escape(inc.ended_at[:19].replace('T', ' ') if inc.ended_at else '—')}</td>"
                f"<td class='mono'>{dur_s}</td><td class='mono'>{rtt_s}</td><td class='mono'>{inc.avg_loss_pct:.1f}%</td></tr>"
            )
            if inc.id is not None:
                snaps = self.service.storage.get_incident_snapshots(inc.id)
                for sn in snaps:
                    stype = html.escape(str(sn.get("snapshot_type", "")))
                    ts = html.escape(str(sn.get("captured_at_utc", ""))[:19].replace("T", " "))
                    payload_preview = html.escape(json.dumps(sn.get("payload", {}), indent=2))
                    snaps_html += (
                        f"<div class='snap'><div class='snap-head'><strong>Incident #{inc.id} &bull; {stype}</strong> "
                        f"<span class='muted mono'>({ts})</span></div><pre>{payload_preview}</pre></div>"
                    )

        if not inc_rows_html:
            inc_rows_html = f"<tr><td colspan='7' class='muted'>{html.escape(t['no_inc'])}</td></tr>"

        peak_rows_html = ""
        for hkey, avg_r, avg_l, cnt in peak_hours:
            peak_rows_html += (
                f"<tr><td class='mono'>{html.escape(hkey)}</td><td class='mono'>{avg_r:.2f} ms</td>"
                f"<td class='mono'>{avg_l:.2f}%</td><td class='mono'>{cnt}</td></tr>"
            )
        if not peak_rows_html:
            peak_rows_html = f"<tr><td colspan='4' class='muted'>{html.escape(t['no_peaks'])}</td></tr>"

        p95_s = f"{summary.p95_latency_ms:.2f} ms" if summary.p95_latency_ms is not None else "—"
        p99_s = f"{p99_ms:.2f} ms" if p99_ms is not None else "—"
        badge_cls = "ok" if sla_met else "bad"

        doc = f"""<!DOCTYPE html>
<html lang="{html.escape(lang)}">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{html.escape(t['title'])} - StillUp</title>
<style>
  :root {{
    color-scheme: dark;
    --bg-canvas: #0F172A;
    --bg-surface: #1B2336;
    --bg-elevated: #1E293B;
    --border-subtle: rgba(148, 163, 184, 0.18);
    --text-primary: #F8FAFC;
    --text-secondary: #CBD5E1;
    --text-muted: #94A3B8;
    --sky: #38BDF8;
    --green: #22C55E;
    --green-text: #4ADE80;
    --amber-text: #FBBF24;
    --red-text: #F87171;
    --orange-text: #FB923C;
    --purple-text: #C084FC;
    --font-sans: 'Fira Sans', 'Segoe UI', system-ui, -apple-system, sans-serif;
    --font-mono: 'Fira Code', 'Cascadia Code', Consolas, ui-monospace, monospace;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: var(--font-sans);
    color: var(--text-primary);
    background: var(--bg-canvas);
    margin: 0;
    padding: 28px 20px;
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }}
  .mono {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
  .page {{
    max-width: 1020px;
    margin: 0 auto;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 28px;
  }}
  .top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    flex-wrap: wrap;
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: 18px;
    margin-bottom: 20px;
  }}
  .brand {{ display: flex; align-items: center; gap: 14px; }}
  .brand-logo {{ width: 38px; height: 38px; border-radius: 9px; flex-shrink: 0; }}
  h1 {{ margin: 0 0 4px; font-size: 20px; font-weight: 700; }}
  h2 {{ margin: 24px 0 10px; font-size: 14.5px; font-weight: 600; color: var(--text-primary); }}
  .muted {{ color: var(--text-muted); font-size: 12.5px; }}
  .btn {{
    background: var(--green);
    color: #0F172A;
    border: 0;
    border-radius: 8px;
    padding: 8px 15px;
    font-size: 13px;
    font-weight: 600;
    font-family: var(--font-sans);
    cursor: pointer;
  }}
  .btn:hover {{ opacity: 0.92; }}
  .badge {{
    display: inline-flex;
    align-items: center;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 600;
    font-family: var(--font-mono);
  }}
  .badge.ok {{ background: rgba(34, 197, 94, 0.16); color: var(--green-text); border: 1px solid rgba(34, 197, 94, 0.42); }}
  .badge.bad {{ background: rgba(239, 68, 68, 0.16); color: var(--red-text); border: 1px solid rgba(239, 68, 68, 0.45); }}
  .badge-ISP_OUTAGE {{ background: rgba(239, 68, 68, 0.18); color: var(--red-text); border: 1px solid rgba(239, 68, 68, 0.42); }}
  .badge-LOCAL_OUTAGE {{ background: rgba(249, 115, 22, 0.18); color: var(--orange-text); border: 1px solid rgba(249, 115, 22, 0.42); }}
  .badge-DNS_OUTAGE {{ background: rgba(168, 85, 247, 0.18); color: var(--purple-text); border: 1px solid rgba(168, 85, 247, 0.42); }}
  .badge-DEGRADED_BURST {{ background: rgba(245, 158, 11, 0.16); color: var(--amber-text); border: 1px solid rgba(245, 158, 11, 0.4); }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 20px; }}
  .kpi {{
    background: var(--bg-elevated);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--sky);
    border-radius: 10px;
    padding: 13px 15px;
  }}
  .kpi-sla {{ border-left-color: {'#22C55E' if sla_met else '#EF4444'}; }}
  .kpi-loss {{ border-left-color: {'#EF4444' if summary.total_downtime_sec > 0 else '#22C55E'}; }}
  .kpi .lbl {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--text-muted); font-weight: 600; }}
  .kpi .val {{ font-size: 18px; font-weight: 700; margin-top: 5px; font-family: var(--font-mono); font-variant-numeric: tabular-nums; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .table-wrap {{
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    overflow: hidden;
    background: var(--bg-elevated);
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  th, td {{ text-align: left; padding: 9px 12px; border-bottom: 1px solid var(--border-subtle); }}
  th {{ background: rgba(15, 23, 42, 0.55); color: var(--text-muted); font-weight: 600; font-size: 11px; text-transform: uppercase; letter-spacing: 0.03em; }}
  tr:last-child td {{ border-bottom: none; }}
  .snap {{
    background: var(--bg-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 12px;
    margin-bottom: 10px;
    font-size: 12px;
  }}
  .snap-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; }}
  .snap pre {{
    margin: 0;
    padding: 10px;
    border-radius: 6px;
    background: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    white-space: pre-wrap;
    word-break: break-word;
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--text-secondary);
    max-height: 220px;
    overflow: auto;
  }}
  footer {{
    margin-top: 26px;
    padding-top: 14px;
    border-top: 1px solid var(--border-subtle);
    font-size: 12px;
    color: var(--text-muted);
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  @media print {{
    :root {{ color-scheme: light; }}
    body {{ background: #FFFFFF; color: #0F172A; padding: 0; }}
    .page {{ background: #FFFFFF; border: 0; padding: 0; }}
    .btn {{ display: none; }}
    .kpi, .table-wrap, .snap {{ background: #FFFFFF; border-color: #CBD5E1; }}
    th {{ background: #F1F5F9; color: #334155; }}
    td, th, .top, footer {{ border-color: #E2E8F0; }}
    .muted, .kpi .lbl, footer {{ color: #475569; }}
    .snap pre {{ background: #F8FAFC; color: #1E293B; border-color: #CBD5E1; max-height: none; }}
  }}
</style>
</head>
<body>
<div class="page">
  <div class="top">
    <div class="brand">
      <img class="brand-logo" src="/static/logo.png" alt="StillUp" />
      <div>
        <h1>{html.escape(t['title'])}</h1>
        <div class="muted">{html.escape(t['window'])}: <strong class="mono">{html.escape(window)}</strong> &bull; {html.escape(t['profile'])}: <strong class="mono">{html.escape(profile)}</strong> &bull; {html.escape(t['generated'])}: <span class="mono">{html.escape(end_dt.strftime('%Y-%m-%d %H:%M UTC'))}</span></div>
      </div>
    </div>
    <div>
      <button class="btn" onclick="window.print()">{html.escape(t['print_btn'])}</button>
    </div>
  </div>

  <div class="kpis">
    <div class="kpi kpi-sla"><div class="lbl">{html.escape(t['sla_actual'])} ({html.escape(t['sla_target'])}: {sla_target:.2f}%)</div><div class="val">{summary.uptime_pct:.2f}% <span class="badge {badge_cls}">{html.escape(t['sla_status'])}</span></div></div>
    <div class="kpi"><div class="lbl">{html.escape(t['p95'])} / {html.escape(t['p99'])}</div><div class="val">{p95_s} / {p99_s}</div></div>
    <div class="kpi kpi-loss"><div class="lbl">{html.escape(t['loss'])} / {html.escape(t['downtime'])}</div><div class="val">{summary.avg_loss_pct:.2f}% / {summary.total_downtime_sec:.0f}s</div></div>
  </div>

  <h2>{html.escape(t['incidents_h'])}</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>ID</th><th>Type</th><th>Started (UTC)</th><th>Ended (UTC)</th><th>Duration</th><th>Peak RTT</th><th>Avg Loss</th></tr></thead>
      <tbody>{inc_rows_html}</tbody>
    </table>
  </div>

  <h2>{html.escape(t['peaks_h'])}</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Hour (UTC)</th><th>Avg RTT</th><th>Avg Loss</th><th>Samples</th></tr></thead>
      <tbody>{peak_rows_html}</tbody>
    </table>
  </div>

  {f"<h2>{html.escape(t['snaps_h'])}</h2>{snaps_html}" if snaps_html else ""}

  <footer><span>StillUp by <a href="https://github.com/f0rlinux-git" target="_blank" rel="noopener noreferrer" style="color:#38BDF8;text-decoration:none;">f0rlinux</a></span><span class="mono">v{html.escape(__version__)}</span></footer>
</div>
</body>
</html>"""
        self._send_bytes(HTTPStatus.OK, "text/html; charset=utf-8", doc.encode("utf-8"))


def create_server(
    service: MonitorService,
    host: str = "127.0.0.1",
    port: int = 8765,
    allow_port_fallback: bool = True,
) -> tuple[StillUpHTTPServer, str]:
    """Bind a StillUpHTTPServer on *host*:*port* (with optional port fallback if busy)."""
    candidate_ports = [port] if (port == 0 or not allow_port_fallback) else list(range(port, port + 11))
    last_exc: OSError | None = None
    for p in candidate_ports:
        try:
            server = StillUpHTTPServer((host, p), StillUpRequestHandler, service=service)
            actual_port = server.server_address[1]
            url = f"http://{host}:{actual_port}"
            return server, url
        except OSError as exc:
            last_exc = exc
            continue
    assert last_exc is not None
    raise last_exc


def open_ui_window(url: str) -> None:
    """Open *url* in a clean standalone app window (Edge/Chrome --app mode on Windows)."""
    if platform.system().lower() == "windows":
        candidates: list[str] = []
        for cmd in ("msedge.exe", "msedge", "chrome.exe", "chrome"):
            found = shutil.which(cmd)
            if found:
                candidates.append(found)
        program_files_roots = [
            os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
            os.environ.get("ProgramFiles", r"C:\Program Files"),
            os.environ.get("LocalAppData", ""),
        ]
        for root in program_files_roots:
            if not root:
                continue
            candidates.extend(
                [
                    str(Path(root) / "Microsoft" / "Edge" / "Application" / "msedge.exe"),
                    str(Path(root) / "Google" / "Chrome" / "Application" / "chrome.exe"),
                ]
            )
        for exe in candidates:
            if exe and Path(exe).is_file():
                try:
                    subprocess.Popen(
                        [exe, f"--app={url}", "--window-size=1360,860"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    return
                except OSError:
                    continue

    webbrowser.open(url)
