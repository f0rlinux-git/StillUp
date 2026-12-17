"""Background monitoring service, live log ring buffer, and SSE event broker for StillUp."""

from __future__ import annotations

import asyncio
import queue
import threading
import time
from collections import deque
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from stillup.alerts import AlertManager
from stillup.analyzer import ConnectionAnalyzer, CycleClassification, CycleOutcome
from stillup.collector import NetworkCollector, ProbeCycleResult, TargetProbeResult
from stillup.config import StillUpConfig, config_to_dict, parse_duration
from stillup.connections import (
    BandwidthSampler,
    NetworkActivitySnapshot,
    capture_snapshot,
    compute_network_profile_id,
    get_interface_telemetry,
    serialize_socket_detail,
)
from stillup.demo import generate_demo_dataset
from stillup.diagnostics import iter_traceroute
from stillup.reporter import GeneratedReport, compute_summary, generate_report
from stillup.storage import Incident, Measurement, Storage, utc_now_iso


@dataclass(slots=True)
class LogEntry:
    """Structured live log event emitted by MonitorService."""

    id: int
    timestamp_utc: str
    level: str  # "OK" | "INFO" | "WARN" | "ERROR"
    category: str  # "PROBE" | "INCIDENT" | "SYSTEM" | "REPORT" | "CONFIG"
    status: str
    message: str
    details: dict[str, Any]


def _serialize_target_result(res: TargetProbeResult) -> dict[str, Any]:
    return {
        "target": res.target,
        "target_type": res.target_type,
        "reachable": res.reachable,
        "rtt_ms": res.rtt_ms,
        "jitter_ms": res.jitter_ms,
        "packet_loss_pct": res.packet_loss_pct,
        "probe_method": res.probe_method,
    }


def serialize_measurement(m: Measurement) -> dict[str, Any]:
    """Serialize a Storage Measurement row into a JSON-ready dict."""
    return {
        "id": m.id,
        "timestamp_utc": m.timestamp_utc,
        "target": m.target,
        "target_type": m.target_type,
        "rtt_ms": m.rtt_ms,
        "jitter_ms": m.jitter_ms,
        "packet_loss_pct": m.packet_loss_pct,
        "status": m.status,
    }


def serialize_incident(inc: Incident) -> dict[str, Any]:
    """Serialize a Storage Incident row into a JSON-ready dict."""
    return {
        "id": inc.id,
        "started_at": inc.started_at,
        "ended_at": inc.ended_at,
        "duration_sec": inc.duration_sec,
        "incident_type": inc.incident_type,
        "max_rtt_ms": inc.max_rtt_ms,
        "avg_loss_pct": inc.avg_loss_pct,
        "resolved": inc.resolved,
    }


def serialize_apps_snapshot(snapshot: NetworkActivitySnapshot) -> dict[str, Any]:
    """Serialize a NetworkActivitySnapshot into a JSON-ready dict."""
    return {
        "timestamp_utc": snapshot.timestamp_utc,
        "download_bps": snapshot.download_bps,
        "upload_bps": snapshot.upload_bps,
        "total_active_connections": snapshot.total_active_connections,
        "access_denied_count": snapshot.access_denied_count,
        "tcp_total": snapshot.tcp_total,
        "udp_total": snapshot.udp_total,
        "listening_total": snapshot.listening_total,
        "external_ips_total": snapshot.external_ips_total,
        "flagged_apps_count": snapshot.flagged_apps_count,
        "connections": [serialize_socket_detail(c) for c in snapshot.connections],
        "apps": [
            {
                "pid": a.pid,
                "name": a.name,
                "established_count": a.established_count,
                "total_connections": a.total_connections,
                "remote_endpoints": list(a.remote_endpoints),
                "protocols": list(a.protocols),
                "exe_path": a.exe_path,
                "username": a.username,
                "tcp_count": a.tcp_count,
                "udp_count": a.udp_count,
                "listening_count": a.listening_count,
                "external_ip_count": a.external_ip_count,
                "local_ports": list(a.local_ports),
                "remote_ports": list(a.remote_ports),
                "services": list(a.services),
                "risk_level": a.risk_level,
                "risk_reasons": list(a.risk_reasons),
                "io_read_bps": a.io_read_bps,
                "io_write_bps": a.io_write_bps,
                "connections": [serialize_socket_detail(c) for c in a.connections],
            }
            for a in snapshot.apps
        ],
    }


def _level_for_classification(classification: CycleClassification) -> str:
    if classification == CycleClassification.OK:
        return "OK"
    if classification == CycleClassification.DEGRADED:
        return "WARN"
    return "ERROR"


class MonitorService:
    """Thread-safe controller managing background probing, logs, apps sampling, and SSE clients."""

    def __init__(
        self,
        config: StillUpConfig,
        config_path: str | Path = "config.yaml",
        storage: Storage | None = None,
        collector: NetworkCollector | None = None,
        tray_ctrl: Any = None,
    ) -> None:
        self.config_path = Path(config_path)
        self.config = config
        self.storage = storage or Storage(config.db_path)
        self.collector = collector or NetworkCollector(
            public_targets=config.public_targets,
            gateway=config.gateway,
            packets_per_probe=config.packets_per_probe,
            timeout_sec=config.timeout_sec,
            dns_targets=config.dns_targets,
            dns_query_domain=config.dns_query_domain,
        )
        self.analyzer = ConnectionAnalyzer(storage=self.storage, thresholds=config.thresholds)
        self.bandwidth_sampler = BandwidthSampler()
        self.bandwidth_sampler.sample_rates()
        self.alert_manager = AlertManager()
        self.tray_ctrl = tray_ctrl

        self._lock = threading.RLock()
        self._probe_lock = threading.Lock()
        self._report_lock = threading.Lock()
        self._subscribers: set[queue.Queue[tuple[str, dict[str, Any]] | None]] = set()
        self._logs: deque[LogEntry] = deque(maxlen=1000)
        self._log_seq = 0
        self._throughput_history: deque[dict[str, Any]] = deque(maxlen=60)

        self._running = False
        self._shutdown_requested = False
        self._monitor_thread: threading.Thread | None = None
        self._stop_event: threading.Event | None = None
        self._apps_stop_event = threading.Event()
        self._apps_thread: threading.Thread | None = None

        self._last_classification: str | None = None
        self._last_outcome: dict[str, Any] | None = None
        self._notified_fallback = False
        self._last_jitter_alert_at: float = 0.0

        self._append_log(
            level="INFO",
            category="SYSTEM",
            status="READY",
            message=f"MonitorService initialized (targets={', '.join(config.public_targets)}, interval={config.probe_interval_sec}s)",
            details={"db_path": config.db_path, "reports_dir": config.reports_dir},
        )

    @property
    def is_running(self) -> bool:
        """Return True if the background monitoring loop is active."""
        with self._lock:
            return bool(self._running and self._monitor_thread and self._monitor_thread.is_alive())

    def get_current_profile_id(self) -> str:
        """Return the privacy-safe hashed profile ID for the current network interface + gateway."""
        gw_ip = getattr(self.collector, "_cached_gateway", None)
        if not gw_ip and hasattr(self.collector, "resolve_gateway"):
            try:
                gw_ip = self.collector.resolve_gateway()
            except Exception:
                gw_ip = None
        return compute_network_profile_id(gw_ip)

    def get_state_payload(self) -> dict[str, Any]:
        """Return current monitor runtime state for SSE and bootstrap endpoints."""
        with self._lock:
            return {
                "running": self.is_running,
                "probe_interval_sec": self.config.probe_interval_sec,
                "using_tcp_fallback": self.collector.using_tcp_fallback,
                "active_incident_id": self.analyzer.active_incident_id,
                "last_classification": self._last_classification,
                "config": config_to_dict(self.config),
            }

    def subscribe(self) -> queue.Queue[tuple[str, dict[str, Any]] | None]:
        """Register a new SSE subscriber queue and ensure the apps sampler thread is running."""
        q: queue.Queue[tuple[str, dict[str, Any]] | None] = queue.Queue(maxsize=256)
        with self._lock:
            self._subscribers.add(q)
            self._ensure_apps_thread_locked()
        return q

    def unsubscribe(self, q: queue.Queue[tuple[str, dict[str, Any]] | None]) -> None:
        """Remove an SSE subscriber queue."""
        with self._lock:
            self._subscribers.discard(q)

    def publish(self, event_name: str, payload: dict[str, Any]) -> None:
        """Broadcast an event to all connected SSE subscribers without blocking."""
        with self._lock:
            subscribers = list(self._subscribers)
        item = (event_name, payload)
        for q in subscribers:
            try:
                q.put_nowait(item)
            except queue.Full:
                try:
                    q.get_nowait()
                except queue.Empty:
                    pass
                try:
                    q.put_nowait(item)
                except queue.Full:
                    pass

    def _append_log(
        self,
        level: str,
        category: str,
        status: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> LogEntry:
        with self._lock:
            self._log_seq += 1
            entry = LogEntry(
                id=self._log_seq,
                timestamp_utc=utc_now_iso(),
                level=level,
                category=category,
                status=status,
                message=message,
                details=details or {},
            )
            self._logs.append(entry)
        payload = asdict(entry)
        self.publish("log", payload)
        return entry

    def record_log(
        self,
        level: str,
        category: str,
        status: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> LogEntry:
        """Append a structured log entry and broadcast it to connected SSE subscribers."""
        return self._append_log(
            level=level,
            category=category,
            status=status,
            message=message,
            details=details,
        )

    def get_logs(
        self,
        limit: int = 200,
        level: str | None = None,
        category: str | None = None,
        query: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return recent log entries filtered by optional level, category, and text query."""
        with self._lock:
            items = list(self._logs)

        level_f = level.strip().upper() if level and level.strip().upper() != "ALL" else None
        cat_f = category.strip().upper() if category and category.strip().upper() != "ALL" else None
        q_f = query.strip().lower() if query and query.strip() else None

        filtered: list[dict[str, Any]] = []
        for entry in items:
            if level_f and entry.level.upper() != level_f:
                continue
            if cat_f and entry.category.upper() != cat_f:
                continue
            if q_f:
                haystack = f"{entry.status} {entry.category} {entry.message}".lower()
                if q_f not in haystack:
                    continue
            filtered.append(asdict(entry))

        if limit > 0 and len(filtered) > limit:
            filtered = filtered[-limit:]
        return filtered

    def get_throughput_history(self) -> list[dict[str, Any]]:
        """Return recent bandwidth samples for live throughput sparklines."""
        with self._lock:
            return list(self._throughput_history)

    def _ensure_apps_thread_locked(self) -> None:
        if self._shutdown_requested:
            return
        if self._apps_thread is not None and self._apps_thread.is_alive():
            return
        self._apps_stop_event.clear()
        self._apps_thread = threading.Thread(
            target=self._apps_sampler_loop,
            name="stillup-apps-sampler",
            daemon=True,
        )
        self._apps_thread.start()

    def _apps_sampler_loop(self) -> None:
        while not self._apps_stop_event.is_set() and not self._shutdown_requested:
            with self._lock:
                has_subs = len(self._subscribers) > 0
            if not has_subs:
                break
            try:
                snapshot = capture_snapshot(self.bandwidth_sampler, include_local=False, top=30)
                payload = serialize_apps_snapshot(snapshot)
                payload["interface_info"] = get_interface_telemetry()
                with self._lock:
                    self._throughput_history.append(
                        {
                            "ts": snapshot.timestamp_utc,
                            "download_bps": snapshot.download_bps,
                            "upload_bps": snapshot.upload_bps,
                        }
                    )
                    payload["throughput_history"] = list(self._throughput_history)
                self.publish("apps", payload)
            except Exception as exc:
                self._append_log(
                    level="WARN",
                    category="SYSTEM",
                    status="APPS_ERR",
                    message=f"Active apps sampler error: {exc}",
                )
            if self._apps_stop_event.wait(2.0):
                break

    def start(self) -> bool:
        """Start the background monitoring loop if not already running."""
        with self._lock:
            if self.is_running:
                return False
            self._shutdown_requested = False
            self._running = True
            self._stop_event = threading.Event()
            self._monitor_thread = threading.Thread(
                target=self._run_monitor_thread,
                args=(self._stop_event,),
                name="stillup-monitor-loop",
                daemon=True,
            )
            self._monitor_thread.start()

        self._append_log(
            level="INFO",
            category="SYSTEM",
            status="STARTED",
            message=(
                f"Background monitoring started (interval={self.config.probe_interval_sec}s, "
                f"targets={', '.join(self.config.public_targets)})"
            ),
        )
        self.publish("state", self.get_state_payload())
        return True

    def stop(self) -> bool:
        """Stop the background monitoring loop cleanly."""
        with self._lock:
            if not self._running and not (self._monitor_thread and self._monitor_thread.is_alive()):
                return False
            self._running = False
            stop_ev = self._stop_event
            thread = self._monitor_thread

        if stop_ev is not None:
            stop_ev.set()
        if thread is not None and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=5.0)

        self._append_log(
            level="INFO",
            category="SYSTEM",
            status="STOPPED",
            message="Background monitoring stopped",
        )
        self.publish("state", self.get_state_payload())
        return True

    def _run_monitor_thread(self, stop_ev: threading.Event) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self._monitor_loop_async(stop_ev))
        except Exception as exc:
            self._append_log(
                level="ERROR",
                category="SYSTEM",
                status="CRASH",
                message=f"Monitor loop exited with error: {exc}",
            )
        finally:
            with self._lock:
                self._running = False
            self.publish("state", self.get_state_payload())
            loop.close()

    async def _monitor_loop_async(self, stop_ev: threading.Event) -> None:
        started_monotonic = time.monotonic()
        report_interval_sec = self.config.scheduled_report_interval_hours * 3600.0
        next_report_at = started_monotonic + report_interval_sec

        while not stop_ev.is_set() and not self._shutdown_requested:
            cycle_start = time.monotonic()
            await self._execute_probe_async()

            now_mono = time.monotonic()
            report_interval_sec = self.config.scheduled_report_interval_hours * 3600.0
            if now_mono >= next_report_at:
                try:
                    self.generate_report_now(
                        window=f"{max(1, int(round(self.config.scheduled_report_interval_hours)))}h",
                        demo=False,
                    )
                    deleted_m, deleted_i = self.prune_old_data()
                    if deleted_m or deleted_i:
                        self._append_log(
                            level="INFO",
                            category="SYSTEM",
                            status="PRUNED",
                            message=f"Pruned {deleted_m} old measurements and {deleted_i} resolved incidents",
                        )
                except Exception as exc:
                    self._append_log(
                        level="ERROR",
                        category="REPORT",
                        status="ERROR",
                        message=f"Scheduled report failed: {exc}",
                    )
                next_report_at = now_mono + report_interval_sec

            sleep_for = max(0.1, self.config.probe_interval_sec - (time.monotonic() - cycle_start))
            end_wait = time.monotonic() + sleep_for
            while not stop_ev.is_set() and not self._shutdown_requested:
                remaining = end_wait - time.monotonic()
                if remaining <= 0:
                    break
                await asyncio.sleep(min(0.25, remaining))

    async def _execute_probe_async(self) -> dict[str, Any]:
        with self._probe_lock:
            cycle = await self.collector.probe_cycle()
            return self._record_cycle(cycle)

    def _record_cycle(self, cycle: ProbeCycleResult) -> dict[str, Any]:
        prev_incident_id = self.analyzer.active_incident_id
        gw_ip = cycle.gateway_result.target if cycle.gateway_result else getattr(self.collector, "_cached_gateway", None)
        profile_id = compute_network_profile_id(gw_ip)
        outcome = self.analyzer.process_cycle(cycle, profile_id=profile_id)

        if self.collector.using_tcp_fallback and not self._notified_fallback:
            self._notified_fallback = True
            self._append_log(
                level="WARN",
                category="SYSTEM",
                status="TCP_FALLBACK",
                message="Unprivileged ICMP blocked by OS; using async TCP latency fallback",
            )

        status_val = outcome.classification.value
        rtt_str = f"{outcome.public_avg_rtt_ms:.1f}ms" if outcome.public_avg_rtt_ms is not None else "N/A"
        jit_str = f"{outcome.public_avg_jitter_ms:.1f}ms" if outcome.public_avg_jitter_ms is not None else "N/A"
        gw_res = cycle.gateway_result
        gw_str = (
            f"{gw_res.target} ({gw_res.rtt_ms:.1f}ms)"
            if gw_res and gw_res.rtt_ms is not None
            else (f"{gw_res.target} (unreachable)" if gw_res else "none")
        )

        self._append_log(
            level=_level_for_classification(outcome.classification),
            category="PROBE",
            status=status_val,
            message=f"public_rtt={rtt_str} jitter={jit_str} loss={outcome.public_avg_loss_pct:.1f}% gw={gw_str}",
            details={
                "public_avg_rtt_ms": outcome.public_avg_rtt_ms,
                "public_avg_jitter_ms": outcome.public_avg_jitter_ms,
                "public_avg_loss_pct": outcome.public_avg_loss_pct,
                "gateway_reachable": outcome.gateway_reachable,
                "dns_reachable": outcome.dns_reachable,
                "dns_avg_rtt_ms": outcome.dns_avg_rtt_ms,
            },
        )

        if prev_incident_id is None and outcome.active_incident_id is not None:
            inc_id = outcome.active_incident_id
            severity = "ERROR" if status_val in ("ISP_OUTAGE", "LOCAL_OUTAGE", "DNS_OUTAGE") else "WARN"
            self._append_log(
                level=severity,
                category="INCIDENT",
                status="OPENED",
                message=f"Incident #{inc_id} opened ({status_val})",
                details={"incident_id": inc_id, "classification": status_val},
            )
            alert_title = f"Incident #{inc_id} Opened ({status_val})"
            alert_msg = f"Connectivity incident #{inc_id} detected: {status_val} (RTT {rtt_str}, Loss {outcome.public_avg_loss_pct:.1f}%)"
            self.publish(
                "alert",
                {
                    "kind": "INCIDENT_OPENED",
                    "title": alert_title,
                    "message": alert_msg,
                    "incident_id": inc_id,
                    "severity": severity,
                },
            )
            self.alert_manager.dispatch_webhook(
                self.config.alerts,
                kind="INCIDENT_OPENED",
                title=alert_title,
                message=alert_msg,
                severity=severity,
                incident_id=inc_id,
            )
            diag_target = self.config.public_targets[0] if self.config.public_targets else "1.1.1.1"
            self._capture_incident_snapshot_async(inc_id, diag_target)
        elif prev_incident_id is not None and outcome.active_incident_id is None:
            self._append_log(
                level="OK",
                category="INCIDENT",
                status="RESOLVED",
                message=f"Incident #{prev_incident_id} resolved; connectivity restored",
                details={"incident_id": prev_incident_id},
            )
            alert_title = f"Incident #{prev_incident_id} Resolved"
            alert_msg = f"Connectivity restored for incident #{prev_incident_id} (RTT {rtt_str})"
            self.publish(
                "alert",
                {
                    "kind": "INCIDENT_RESOLVED",
                    "title": alert_title,
                    "message": alert_msg,
                    "incident_id": prev_incident_id,
                    "severity": "OK",
                },
            )
            self.alert_manager.dispatch_webhook(
                self.config.alerts,
                kind="INCIDENT_RESOLVED",
                title=alert_title,
                message=alert_msg,
                severity="OK",
                incident_id=prev_incident_id,
            )

        if (
            outcome.public_avg_jitter_ms is not None
            and outcome.public_avg_jitter_ms > self.config.alerts.jitter_alert_ms
        ):
            now_mono = time.monotonic()
            if (now_mono - self._last_jitter_alert_at) >= 60.0:
                self._last_jitter_alert_at = now_mono
                jit_title = "High Jitter Detected"
                jit_msg = (
                    f"Average jitter {outcome.public_avg_jitter_ms:.1f}ms exceeded "
                    f"threshold {self.config.alerts.jitter_alert_ms:.1f}ms"
                )
                self.publish(
                    "alert",
                    {
                        "kind": "HIGH_JITTER",
                        "title": jit_title,
                        "message": jit_msg,
                        "incident_id": outcome.active_incident_id,
                        "severity": "WARN",
                    },
                )
                self.alert_manager.dispatch_webhook(
                    self.config.alerts,
                    kind="HIGH_JITTER",
                    title=jit_title,
                    message=jit_msg,
                    severity="WARN",
                    incident_id=outcome.active_incident_id,
                )

        if self.tray_ctrl is not None:
            try:
                self.tray_ctrl.update_status(
                    status_val,
                    f"StillUp: {status_val} | RTT {rtt_str} | Loss {outcome.public_avg_loss_pct:.0f}%",
                )
            except Exception:
                pass

        summary_24h = self.get_summary_dict("24h")
        payload = self._build_probe_payload(cycle, outcome, summary_24h)
        with self._lock:
            self._last_classification = status_val
            self._last_outcome = payload
        self.publish("probe", payload)
        return payload

    def _build_probe_payload(
        self,
        cycle: ProbeCycleResult,
        outcome: CycleOutcome,
        summary_24h: dict[str, Any],
    ) -> dict[str, Any]:
        targets: list[dict[str, Any]] = []
        if cycle.gateway_result is not None:
            targets.append(_serialize_target_result(cycle.gateway_result))
        for pub in cycle.public_results:
            targets.append(_serialize_target_result(pub))
        for dns_res in cycle.dns_results:
            targets.append(_serialize_target_result(dns_res))

        return {
            "timestamp_utc": outcome.timestamp_utc,
            "classification": outcome.classification.value,
            "gateway_reachable": outcome.gateway_reachable,
            "public_reachable": outcome.public_reachable,
            "public_avg_rtt_ms": outcome.public_avg_rtt_ms,
            "public_avg_jitter_ms": outcome.public_avg_jitter_ms,
            "public_avg_loss_pct": outcome.public_avg_loss_pct,
            "dns_reachable": outcome.dns_reachable,
            "dns_avg_rtt_ms": outcome.dns_avg_rtt_ms,
            "active_incident_id": outcome.active_incident_id,
            "using_tcp_fallback": self.collector.using_tcp_fallback,
            "gateway_rtt_ms": cycle.gateway_result.rtt_ms if cycle.gateway_result else None,
            "interface_info": get_interface_telemetry(),
            "targets": targets,
            "summary_24h": summary_24h,
        }

    def _capture_incident_snapshot_async(self, incident_id: int, target: str) -> None:
        """Capture quick 10-hop traceroute + top 10 active apps snapshot in a background thread."""
        if self._shutdown_requested:
            return

        def _worker() -> None:
            try:
                snap = capture_snapshot(self.bandwidth_sampler, include_local=False, top=10)
                if not self._shutdown_requested:
                    self.storage.save_incident_snapshot(
                        incident_id,
                        "apps",
                        serialize_apps_snapshot(snap),
                    )
            except Exception:
                pass
            try:
                hops = [asdict(h) for h in iter_traceroute(target, max_hops=10, timeout_sec=1.5)]
                if not self._shutdown_requested:
                    self.storage.save_incident_snapshot(
                        incident_id,
                        "traceroute",
                        {"target": target, "hops": hops},
                    )
            except Exception:
                pass

        thread = threading.Thread(target=_worker, name=f"stillup-snap-{incident_id}", daemon=True)
        thread.start()

    def trigger_probe_now(self) -> dict[str, Any]:
        """Run a single dual-layer probe cycle synchronously and broadcast the result."""
        cycle = asyncio.run(self._probe_once_async())
        return self._record_cycle(cycle)

    async def _probe_once_async(self) -> ProbeCycleResult:
        with self._probe_lock:
            return await self.collector.probe_cycle()

    def get_summary_dict(self, window: str = "24h") -> dict[str, Any]:
        """Compute KPI summary dictionary for the requested time window."""
        delta = parse_duration(window)
        end_dt = datetime.now(timezone.utc)
        start_dt = end_dt - delta
        measurements = self.storage.get_measurements(
            start_utc=start_dt.isoformat(),
            end_utc=end_dt.isoformat(),
        )
        incidents = self.storage.get_incidents(
            start_utc=start_dt.isoformat(),
            end_utc=end_dt.isoformat(),
        )
        s = compute_summary(measurements, incidents, start_dt, end_dt)
        return {
            "start_utc": s.start_utc.isoformat(),
            "end_utc": s.end_utc.isoformat(),
            "total_cycles": s.total_cycles,
            "uptime_pct": s.uptime_pct,
            "avg_latency_ms": s.avg_latency_ms,
            "p95_latency_ms": s.p95_latency_ms,
            "p99_latency_ms": s.p99_latency_ms,
            "avg_jitter_ms": s.avg_jitter_ms,
            "avg_loss_pct": s.avg_loss_pct,
            "total_incidents": s.total_incidents,
            "outage_count": s.outage_count,
            "isp_outage_count": s.isp_outage_count,
            "local_outage_count": s.local_outage_count,
            "dns_outage_count": s.dns_outage_count,
            "degraded_count": s.degraded_count,
            "total_downtime_sec": s.total_downtime_sec,
        }

    def generate_report_now(self, window: str = "24h", demo: bool = False) -> GeneratedReport:
        """Generate PNG + Markdown + HTML report files in a thread-safe manner."""
        with self._report_lock:
            if demo:
                measurements, incidents, start_dt, end_dt = generate_demo_dataset()
            else:
                delta = parse_duration(window)
                end_dt = datetime.now(timezone.utc)
                start_dt = end_dt - delta
                measurements = self.storage.get_measurements(
                    start_utc=start_dt.isoformat(),
                    end_utc=end_dt.isoformat(),
                )
                incidents = self.storage.get_incidents(
                    start_utc=start_dt.isoformat(),
                    end_utc=end_dt.isoformat(),
                )

            generated = generate_report(
                measurements=measurements,
                incidents=incidents,
                start_utc=start_dt,
                end_utc=end_dt,
                output_dir=self.config.reports_dir,
                high_latency_ms=self.config.thresholds.high_latency_ms,
                sla_target_pct=self.config.sla_target_pct,
            )

        self._append_log(
            level="INFO",
            category="REPORT",
            status="GENERATED",
            message=f"Generated {'demo ' if demo else ''}report {generated.png_path.stem} (uptime={generated.summary.uptime_pct:.2f}%)",
            details={"stem": generated.png_path.stem, "demo": demo, "window": window},
        )
        return generated

    def prune_old_data(self) -> tuple[int, int]:
        """Prune measurements and resolved incidents older than configured retention_days."""
        deleted_m, deleted_i = self.storage.prune_old_data(self.config.retention_days)
        self._append_log(
            level="INFO",
            category="SYSTEM",
            status="PRUNED",
            message=f"Pruned {deleted_m} measurements and {deleted_i} resolved incidents (retention={self.config.retention_days}d)",
            details={"deleted_measurements": deleted_m, "deleted_incidents": deleted_i},
        )
        return deleted_m, deleted_i

    def reload_config(self, new_cfg: StillUpConfig) -> None:
        """Apply updated configuration to collector, analyzer, and service state."""
        with self._lock:
            self.config = new_cfg
            self.collector.public_targets = list(new_cfg.public_targets)
            self.collector.dns_targets = list(new_cfg.dns_targets)
            self.collector.dns_query_domain = new_cfg.dns_query_domain
            self.collector.gateway_setting = new_cfg.gateway
            self.collector.packets_per_probe = new_cfg.packets_per_probe
            self.collector.timeout_sec = new_cfg.timeout_sec
            self.analyzer.thresholds = new_cfg.thresholds

        self._append_log(
            level="INFO",
            category="CONFIG",
            status="UPDATED",
            message=(
                f"Configuration updated (interval={new_cfg.probe_interval_sec}s, "
                f"targets={', '.join(new_cfg.public_targets)}, high_latency={new_cfg.thresholds.high_latency_ms}ms)"
            ),
        )
        self.publish("state", self.get_state_payload())

    def shutdown(self) -> None:
        """Stop monitoring, wake all SSE subscribers, and close SQLite storage."""
        self.stop()
        with self._lock:
            self._shutdown_requested = True
            self._apps_stop_event.set()
            subs = list(self._subscribers)
            self._subscribers.clear()

        for q in subs:
            try:
                q.put_nowait(None)
            except queue.Full:
                try:
                    q.get_nowait()
                except queue.Empty:
                    pass
                try:
                    q.put_nowait(None)
                except queue.Full:
                    pass

        if self._apps_thread is not None and self._apps_thread.is_alive():
            self._apps_thread.join(timeout=2.0)

        self.storage.close()
