"""Smart alerting, quiet hours, and privacy-safe webhook dispatch for StillUp."""

from __future__ import annotations

import json
import threading
import urllib.request
from datetime import datetime
from typing import Any

from stillup.config import AlertsConfig, StillUpConfig
from stillup.storage import utc_now_iso

_FORBIDDEN_PRIVACY_KEYS = frozenset({"public_ip", "ip_public", "ssid", "bssid", "mac", "mac_address"})


def _sanitize_details(details: dict[str, Any] | None) -> dict[str, Any]:
    """Strip any privacy-sensitive keys (public IP, SSID, BSSID, MAC) before webhook dispatch."""
    if not details:
        return {}
    return {k: v for k, v in details.items() if str(k).lower() not in _FORBIDDEN_PRIVACY_KEYS}


def _parse_hhmm_minutes(value: str) -> int | None:
    cleaned = value.strip()
    if not cleaned or ":" not in cleaned:
        return None
    parts = cleaned.split(":", 1)
    try:
        hour = int(parts[0])
        minute = int(parts[1])
    except ValueError:
        return None
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return None
    return hour * 60 + minute


class AlertManager:
    """Manages quiet-hours filtering, privacy-safe webhook formatting, and async dispatch."""

    @staticmethod
    def is_quiet_hours(alerts_cfg: AlertsConfig, now_dt: datetime | None = None) -> bool:
        """Return True if *now_dt* falls within configured quiet_hours_start..quiet_hours_end."""
        start_min = _parse_hhmm_minutes(alerts_cfg.quiet_hours_start)
        end_min = _parse_hhmm_minutes(alerts_cfg.quiet_hours_end)
        if start_min is None or end_min is None:
            return False

        ref = now_dt or datetime.now()
        current_min = ref.hour * 60 + ref.minute
        if start_min == end_min:
            return True
        if start_min < end_min:
            return start_min <= current_min < end_min
        # Overnight window (e.g. 23:00 -> 07:00)
        return current_min >= start_min or current_min < end_min

    @staticmethod
    def format_webhook_payload(
        webhook_format: str,
        kind: str,
        title: str,
        message: str,
        severity: str,
        incident_id: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Format a privacy-safe webhook payload for generic, Discord, or Telegram."""
        fmt = (webhook_format or "generic").strip().lower()
        clean_details = _sanitize_details(details)
        ts = utc_now_iso()

        if fmt == "discord":
            color = 0xF85149 if severity == "ERROR" else (0xD29922 if severity == "WARN" else 0x3FB950)
            fields: list[dict[str, Any]] = [
                {"name": "Kind", "value": kind, "inline": True},
                {"name": "Severity", "value": severity, "inline": True},
            ]
            if incident_id is not None:
                fields.append({"name": "Incident", "value": f"#{incident_id}", "inline": True})
            return {
                "username": "StillUp",
                "embeds": [
                    {
                        "title": title,
                        "description": message,
                        "color": color,
                        "fields": fields,
                        "timestamp": ts,
                    }
                ],
            }

        if fmt == "telegram":
            inc_suffix = f" (Incident #{incident_id})" if incident_id is not None else ""
            return {
                "text": f"[{severity}] {title}{inc_suffix}\n{message}",
            }

        return {
            "source": "stillup",
            "kind": kind,
            "severity": severity,
            "title": title,
            "message": message,
            "incident_id": incident_id,
            "timestamp_utc": ts,
            "details": clean_details,
        }

    def _post_webhook(self, url: str, payload: dict[str, Any], timeout_sec: float = 5.0) -> None:
        data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "StillUp/0.1",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            resp.read()

    def dispatch_webhook(
        self,
        alerts_cfg: AlertsConfig,
        kind: str,
        title: str,
        message: str,
        severity: str,
        incident_id: int | None = None,
        details: dict[str, Any] | None = None,
        blocking: bool = False,
        ignore_quiet_hours: bool = False,
    ) -> bool:
        """Dispatch a webhook notification if URL is configured and not in quiet hours."""
        url = (alerts_cfg.webhook_url or "").strip()
        if not url:
            return False
        if not ignore_quiet_hours and self.is_quiet_hours(alerts_cfg):
            return False

        payload = self.format_webhook_payload(
            webhook_format=alerts_cfg.webhook_format,
            kind=kind,
            title=title,
            message=message,
            severity=severity,
            incident_id=incident_id,
            details=details,
        )

        if blocking:
            self._post_webhook(url, payload)
            return True

        def _worker() -> None:
            try:
                self._post_webhook(url, payload)
            except Exception:
                pass

        thread = threading.Thread(target=_worker, name="stillup-webhook", daemon=True)
        thread.start()
        return True


def send_test_alert(cfg: StillUpConfig, manager: AlertManager | None = None) -> dict[str, Any]:
    """Send a test alert (and synchronous webhook if configured) for Settings verification."""
    mgr = manager or AlertManager()
    url = (cfg.alerts.webhook_url or "").strip()
    webhook_sent = False
    webhook_error: str | None = None
    if url:
        try:
            webhook_sent = mgr.dispatch_webhook(
                alerts_cfg=cfg.alerts,
                kind="TEST",
                title="StillUp Test Alert",
                message="Test alert from StillUp Smart Alerts",
                severity="INFO",
                blocking=True,
                ignore_quiet_hours=True,
            )
        except Exception as exc:
            webhook_error = str(exc)

    return {
        "ok": webhook_error is None,
        "webhook_configured": bool(url),
        "webhook_sent": webhook_sent,
        "webhook_error": webhook_error,
        "quiet_hours_active": mgr.is_quiet_hours(cfg.alerts),
    }
