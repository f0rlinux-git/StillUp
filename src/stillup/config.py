"""Configuration loading, default generation, and validation for StillUp."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import timedelta
from pathlib import Path
import re
from typing import Any

import yaml

DEFAULT_CONFIG_YAML = """# StillUp Configuration
# All timestamps are stored internally in UTC (ISO-8601).

probe_interval_sec: 5
packets_per_probe: 3
timeout_sec: 2.0

# Public DNS/anycast targets used to verify upstream internet connectivity.
public_targets:
  - "1.1.1.1"
  - "8.8.8.8"

# DNS resolvers and domain used for UDP/53 DNS health probing.
dns_targets:
  - "1.1.1.1"
  - "8.8.8.8"
dns_query_domain: "example.com"

# Default gateway IP or "auto" for automatic cross-platform detection.
gateway: "auto"

thresholds:
  high_latency_ms: 100.0
  packet_loss_pct: 5.0
  outage_consecutive_failures: 3
  recovery_consecutive_successes: 2

alerts:
  desktop_notifications: true
  sound_enabled: false
  webhook_url: ""
  webhook_format: "generic"
  jitter_alert_ms: 30.0
  quiet_hours_start: ""
  quiet_hours_end: ""

# Storage and reporting paths (relative to working directory or absolute).
db_path: "data/stillup.db"
reports_dir: "reports"
scheduled_report_interval_hours: 24
retention_days: 90
sla_target_pct: 99.5
"""


@dataclass(slots=True)
class ThresholdsConfig:
    """Thresholds controlling degradation and outage incident state transitions."""

    high_latency_ms: float = 100.0
    packet_loss_pct: float = 5.0
    outage_consecutive_failures: int = 3
    recovery_consecutive_successes: int = 2


@dataclass(slots=True)
class AlertsConfig:
    """Alerting, desktop notification, quiet-hours, and webhook settings."""

    desktop_notifications: bool = True
    sound_enabled: bool = False
    webhook_url: str = ""
    webhook_format: str = "generic"
    jitter_alert_ms: float = 30.0
    quiet_hours_start: str = ""
    quiet_hours_end: str = ""


@dataclass(slots=True)
class StillUpConfig:
    """Top-level configuration for StillUp."""

    probe_interval_sec: float = 5.0
    packets_per_probe: int = 3
    timeout_sec: float = 2.0
    public_targets: list[str] = field(default_factory=lambda: ["1.1.1.1", "8.8.8.8"])
    dns_targets: list[str] = field(default_factory=lambda: ["1.1.1.1", "8.8.8.8"])
    dns_query_domain: str = "example.com"
    gateway: str = "auto"
    thresholds: ThresholdsConfig = field(default_factory=ThresholdsConfig)
    alerts: AlertsConfig = field(default_factory=AlertsConfig)
    db_path: str = "data/stillup.db"
    reports_dir: str = "reports"
    scheduled_report_interval_hours: float = 24.0
    retention_days: int = 90
    sla_target_pct: float = 99.5


def create_default_config(path: str | Path) -> Path:
    """Write the default configuration YAML to *path* and return its resolved Path."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(DEFAULT_CONFIG_YAML, encoding="utf-8")
    return target


_HHMM_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")


def _validate_config(cfg: StillUpConfig) -> None:
    """Validate configuration ranges and invariants."""
    if cfg.probe_interval_sec <= 0:
        raise ValueError("probe_interval_sec must be greater than 0.")
    if cfg.packets_per_probe < 1:
        raise ValueError("packets_per_probe must be at least 1.")
    if cfg.timeout_sec <= 0:
        raise ValueError("timeout_sec must be greater than 0.")
    if not cfg.public_targets:
        raise ValueError("public_targets must contain at least one target.")
    if not cfg.dns_query_domain or not cfg.dns_query_domain.strip():
        raise ValueError("dns_query_domain must be a non-empty domain.")
    if not cfg.gateway or not cfg.gateway.strip():
        raise ValueError("gateway must be 'auto' or a non-empty IP/hostname.")
    if cfg.thresholds.high_latency_ms <= 0:
        raise ValueError("thresholds.high_latency_ms must be greater than 0.")
    if not (0.0 <= cfg.thresholds.packet_loss_pct <= 100.0):
        raise ValueError("thresholds.packet_loss_pct must be between 0 and 100.")
    if cfg.thresholds.outage_consecutive_failures < 1:
        raise ValueError("thresholds.outage_consecutive_failures must be at least 1.")
    if cfg.thresholds.recovery_consecutive_successes < 1:
        raise ValueError("thresholds.recovery_consecutive_successes must be at least 1.")
    if cfg.scheduled_report_interval_hours <= 0:
        raise ValueError("scheduled_report_interval_hours must be greater than 0.")
    if cfg.retention_days < 1:
        raise ValueError("retention_days must be at least 1.")
    if not (0.0 < cfg.sla_target_pct <= 100.0):
        raise ValueError("sla_target_pct must be > 0 and <= 100.")
    if cfg.alerts.webhook_format not in ("generic", "discord", "telegram"):
        raise ValueError("alerts.webhook_format must be 'generic', 'discord', or 'telegram'.")
    if cfg.alerts.jitter_alert_ms <= 0:
        raise ValueError("alerts.jitter_alert_ms must be greater than 0.")
    if cfg.alerts.webhook_url and not cfg.alerts.webhook_url.startswith(("http://", "https://")):
        raise ValueError("alerts.webhook_url must start with http:// or https://.")
    qs = cfg.alerts.quiet_hours_start
    qe = cfg.alerts.quiet_hours_end
    if (qs and not qe) or (qe and not qs):
        raise ValueError("Both alerts.quiet_hours_start and alerts.quiet_hours_end must be set together.")
    if qs and not _HHMM_RE.fullmatch(qs):
        raise ValueError("alerts.quiet_hours_start must be in HH:MM 24-hour format.")
    if qe and not _HHMM_RE.fullmatch(qe):
        raise ValueError("alerts.quiet_hours_end must be in HH:MM 24-hour format.")


def load_config(path: str | Path = "config.yaml") -> StillUpConfig:
    """Load configuration from *path*, creating a default file if it does not exist.

    Partial YAML files are merged cleanly with dataclass defaults.
    """
    cfg_path = Path(path)
    if not cfg_path.exists():
        create_default_config(cfg_path)

    raw_text = cfg_path.read_text(encoding="utf-8")
    data: dict[str, Any] = yaml.safe_load(raw_text) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Configuration file {cfg_path} must contain a YAML mapping.")

    defaults = StillUpConfig()
    default_thresh = ThresholdsConfig()
    raw_thresh = data.get("thresholds") or {}
    if not isinstance(raw_thresh, dict):
        raise ValueError("'thresholds' in configuration must be a mapping.")

    thresholds = ThresholdsConfig(
        high_latency_ms=float(raw_thresh.get("high_latency_ms", default_thresh.high_latency_ms)),
        packet_loss_pct=float(raw_thresh.get("packet_loss_pct", default_thresh.packet_loss_pct)),
        outage_consecutive_failures=int(
            raw_thresh.get("outage_consecutive_failures", default_thresh.outage_consecutive_failures)
        ),
        recovery_consecutive_successes=int(
            raw_thresh.get("recovery_consecutive_successes", default_thresh.recovery_consecutive_successes)
        ),
    )

    raw_targets = data.get("public_targets", defaults.public_targets)
    if not isinstance(raw_targets, list):
        raise ValueError("'public_targets' must be a list of hostnames or IP addresses.")
    public_targets = [str(t).strip() for t in raw_targets if str(t).strip()]

    raw_dns_targets = data.get("dns_targets", defaults.dns_targets)
    if not isinstance(raw_dns_targets, list):
        raise ValueError("'dns_targets' must be a list of DNS resolver IP addresses.")
    dns_targets = [str(t).strip() for t in raw_dns_targets if str(t).strip()]

    raw_alerts = data.get("alerts") or {}
    if not isinstance(raw_alerts, dict):
        raise ValueError("'alerts' in configuration must be a mapping.")
    default_alerts = AlertsConfig()
    alerts = AlertsConfig(
        desktop_notifications=bool(raw_alerts.get("desktop_notifications", default_alerts.desktop_notifications)),
        sound_enabled=bool(raw_alerts.get("sound_enabled", default_alerts.sound_enabled)),
        webhook_url=str(raw_alerts.get("webhook_url", default_alerts.webhook_url)).strip(),
        webhook_format=str(raw_alerts.get("webhook_format", default_alerts.webhook_format)).strip().lower(),
        jitter_alert_ms=float(raw_alerts.get("jitter_alert_ms", default_alerts.jitter_alert_ms)),
        quiet_hours_start=str(raw_alerts.get("quiet_hours_start", default_alerts.quiet_hours_start)).strip(),
        quiet_hours_end=str(raw_alerts.get("quiet_hours_end", default_alerts.quiet_hours_end)).strip(),
    )

    cfg = StillUpConfig(
        probe_interval_sec=float(data.get("probe_interval_sec", defaults.probe_interval_sec)),
        packets_per_probe=int(data.get("packets_per_probe", defaults.packets_per_probe)),
        timeout_sec=float(data.get("timeout_sec", defaults.timeout_sec)),
        public_targets=public_targets,
        dns_targets=dns_targets,
        dns_query_domain=str(data.get("dns_query_domain", defaults.dns_query_domain)).strip(),
        gateway=str(data.get("gateway", defaults.gateway)).strip(),
        thresholds=thresholds,
        alerts=alerts,
        db_path=str(data.get("db_path", defaults.db_path)),
        reports_dir=str(data.get("reports_dir", defaults.reports_dir)),
        scheduled_report_interval_hours=float(
            data.get("scheduled_report_interval_hours", defaults.scheduled_report_interval_hours)
        ),
        retention_days=int(data.get("retention_days", defaults.retention_days)),
        sla_target_pct=float(data.get("sla_target_pct", defaults.sla_target_pct)),
    )
    _validate_config(cfg)
    return cfg


def parse_duration(spec: str) -> timedelta:
    """Parse a human duration string like '24h', '7d', '30m', or '1h30m' into a timedelta."""
    cleaned = spec.strip().lower()
    match = re.fullmatch(r"(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?", cleaned)
    if not match or not any(match.groups()):
        raise ValueError(f"Invalid duration '{spec}'. Examples: 15m, 1h, 24h, 7d.")
    days = int(match.group(1) or 0)
    hours = int(match.group(2) or 0)
    minutes = int(match.group(3) or 0)
    delta = timedelta(days=days, hours=hours, minutes=minutes)
    if delta.total_seconds() <= 0:
        raise ValueError("Duration must be greater than 0.")
    return delta


def config_to_dict(cfg: StillUpConfig) -> dict[str, Any]:
    """Serialize *cfg* into a plain JSON/YAML-compatible dictionary."""
    return asdict(cfg)


def config_from_dict(
    data: dict[str, Any],
    base: StillUpConfig | None = None,
) -> StillUpConfig:
    """Build and validate a StillUpConfig from a mapping, falling back to *base* or defaults."""
    if not isinstance(data, dict):
        raise ValueError("Configuration payload must be a mapping.")

    defaults = base or StillUpConfig()
    default_thresh = defaults.thresholds
    raw_thresh = data.get("thresholds")
    if raw_thresh is None:
        raw_thresh = {}
    if not isinstance(raw_thresh, dict):
        raise ValueError("'thresholds' in configuration must be a mapping.")

    thresholds = ThresholdsConfig(
        high_latency_ms=float(raw_thresh.get("high_latency_ms", default_thresh.high_latency_ms)),
        packet_loss_pct=float(raw_thresh.get("packet_loss_pct", default_thresh.packet_loss_pct)),
        outage_consecutive_failures=int(
            raw_thresh.get("outage_consecutive_failures", default_thresh.outage_consecutive_failures)
        ),
        recovery_consecutive_successes=int(
            raw_thresh.get("recovery_consecutive_successes", default_thresh.recovery_consecutive_successes)
        ),
    )

    raw_targets = data.get("public_targets", defaults.public_targets)
    if isinstance(raw_targets, str):
        raw_targets = [part.strip() for part in raw_targets.replace("\n", ",").split(",")]
    if not isinstance(raw_targets, list):
        raise ValueError("'public_targets' must be a list of hostnames or IP addresses.")
    public_targets = [str(t).strip() for t in raw_targets if str(t).strip()]

    raw_dns_targets = data.get("dns_targets", defaults.dns_targets)
    if isinstance(raw_dns_targets, str):
        raw_dns_targets = [part.strip() for part in raw_dns_targets.replace("\n", ",").split(",")]
    if not isinstance(raw_dns_targets, list):
        raise ValueError("'dns_targets' must be a list of DNS resolver IP addresses.")
    dns_targets = [str(t).strip() for t in raw_dns_targets if str(t).strip()]

    raw_alerts = data.get("alerts")
    if raw_alerts is None:
        raw_alerts = {}
    if not isinstance(raw_alerts, dict):
        raise ValueError("'alerts' in configuration must be a mapping.")
    default_alerts = defaults.alerts
    alerts = AlertsConfig(
        desktop_notifications=bool(raw_alerts.get("desktop_notifications", default_alerts.desktop_notifications)),
        sound_enabled=bool(raw_alerts.get("sound_enabled", default_alerts.sound_enabled)),
        webhook_url=str(raw_alerts.get("webhook_url", default_alerts.webhook_url)).strip(),
        webhook_format=str(raw_alerts.get("webhook_format", default_alerts.webhook_format)).strip().lower(),
        jitter_alert_ms=float(raw_alerts.get("jitter_alert_ms", default_alerts.jitter_alert_ms)),
        quiet_hours_start=str(raw_alerts.get("quiet_hours_start", default_alerts.quiet_hours_start)).strip(),
        quiet_hours_end=str(raw_alerts.get("quiet_hours_end", default_alerts.quiet_hours_end)).strip(),
    )

    cfg = StillUpConfig(
        probe_interval_sec=float(data.get("probe_interval_sec", defaults.probe_interval_sec)),
        packets_per_probe=int(data.get("packets_per_probe", defaults.packets_per_probe)),
        timeout_sec=float(data.get("timeout_sec", defaults.timeout_sec)),
        public_targets=public_targets,
        dns_targets=dns_targets,
        dns_query_domain=str(data.get("dns_query_domain", defaults.dns_query_domain)).strip(),
        gateway=str(data.get("gateway", defaults.gateway)).strip(),
        thresholds=thresholds,
        alerts=alerts,
        db_path=str(data.get("db_path", defaults.db_path)).strip() or defaults.db_path,
        reports_dir=str(data.get("reports_dir", defaults.reports_dir)).strip() or defaults.reports_dir,
        scheduled_report_interval_hours=float(
            data.get("scheduled_report_interval_hours", defaults.scheduled_report_interval_hours)
        ),
        retention_days=int(data.get("retention_days", defaults.retention_days)),
        sla_target_pct=float(data.get("sla_target_pct", defaults.sla_target_pct)),
    )
    _validate_config(cfg)
    return cfg


def save_config(cfg: StillUpConfig, path: str | Path = "config.yaml") -> Path:
    """Validate and write *cfg* to *path* as clean YAML."""
    _validate_config(cfg)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    rendered = yaml.safe_dump(
        config_to_dict(cfg),
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
    )
    target.write_text(rendered, encoding="utf-8")
    return target
