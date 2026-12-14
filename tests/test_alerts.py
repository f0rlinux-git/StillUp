"""Unit tests for AlertsConfig validation, quiet hours, privacy-safe formatting, and webhook dispatch."""

from __future__ import annotations

import json
from datetime import datetime

import pytest

from stillup.alerts import AlertManager, send_test_alert
from stillup.config import AlertsConfig, StillUpConfig, config_from_dict


def test_alerts_config_validation() -> None:
    cfg = config_from_dict(
        {
            "alerts": {
                "desktop_notifications": False,
                "sound_enabled": True,
                "webhook_url": "https://example.com/hook",
                "webhook_format": "discord",
                "jitter_alert_ms": 25.0,
                "quiet_hours_start": "23:00",
                "quiet_hours_end": "07:00",
            }
        }
    )
    assert cfg.alerts.desktop_notifications is False
    assert cfg.alerts.sound_enabled is True
    assert cfg.alerts.webhook_format == "discord"
    assert cfg.alerts.jitter_alert_ms == 25.0

    with pytest.raises(ValueError):
        config_from_dict({"alerts": {"webhook_format": "slack"}})
    with pytest.raises(ValueError):
        config_from_dict({"alerts": {"webhook_url": "ftp://example.com/hook"}})
    with pytest.raises(ValueError):
        config_from_dict({"alerts": {"quiet_hours_start": "23:00", "quiet_hours_end": ""}})
    with pytest.raises(ValueError):
        config_from_dict({"alerts": {"quiet_hours_start": "25:99", "quiet_hours_end": "07:00"}})


def test_quiet_hours_same_day_and_overnight() -> None:
    mgr = AlertManager()
    overnight = AlertsConfig(quiet_hours_start="23:00", quiet_hours_end="07:00")
    assert mgr.is_quiet_hours(overnight, datetime(2026, 12, 14, 23, 30)) is True
    assert mgr.is_quiet_hours(overnight, datetime(2026, 12, 14, 3, 15)) is True
    assert mgr.is_quiet_hours(overnight, datetime(2026, 12, 14, 12, 0)) is False

    same_day = AlertsConfig(quiet_hours_start="09:00", quiet_hours_end="17:00")
    assert mgr.is_quiet_hours(same_day, datetime(2026, 12, 14, 10, 0)) is True
    assert mgr.is_quiet_hours(same_day, datetime(2026, 12, 14, 18, 0)) is False

    disabled = AlertsConfig(quiet_hours_start="", quiet_hours_end="")
    assert mgr.is_quiet_hours(disabled, datetime(2026, 12, 14, 3, 0)) is False


def test_webhook_payload_formats_and_privacy(monkeypatch) -> None:
    mgr = AlertManager()
    generic = mgr.format_webhook_payload(
        "generic",
        kind="INCIDENT_OPENED",
        title="Outage",
        message="ISP outage detected",
        severity="ERROR",
        incident_id=7,
        details={"public_ip": "203.0.113.5", "ssid": "SecretWiFi", "mac": "aa:bb:cc", "loss_pct": 100.0},
    )
    serialized = json.dumps(generic)
    assert "203.0.113.5" not in serialized
    assert "SecretWiFi" not in serialized
    assert "aa:bb:cc" not in serialized
    assert generic["details"] == {"loss_pct": 100.0}

    discord = mgr.format_webhook_payload("discord", "INCIDENT_OPENED", "Outage", "Msg", "ERROR", incident_id=7)
    assert "embeds" in discord and discord["embeds"][0]["title"] == "Outage"

    telegram = mgr.format_webhook_payload("telegram", "INCIDENT_RESOLVED", "Restored", "Msg", "OK", incident_id=7)
    assert "[OK] Restored" in telegram["text"]

    # Mocked webhook dispatch respects quiet hours
    sent_urls: list[str] = []
    monkeypatch.setattr(mgr, "_post_webhook", lambda url, payload, timeout_sec=5.0: sent_urls.append(url))
    monkeypatch.setattr(mgr, "is_quiet_hours", lambda cfg, now_dt=None: True)
    assert (
        mgr.dispatch_webhook(
            AlertsConfig(webhook_url="https://example.com/hook"),
            kind="INCIDENT_OPENED",
            title="T",
            message="M",
            severity="ERROR",
            blocking=True,
        )
        is False
    )
    assert sent_urls == []

    # send_test_alert bypasses quiet hours and dispatches synchronously
    res = send_test_alert(StillUpConfig(alerts=AlertsConfig(webhook_url="https://example.com/hook")), manager=mgr)
    assert res["ok"] is True
    assert res["webhook_sent"] is True
    assert sent_urls == ["https://example.com/hook"]
