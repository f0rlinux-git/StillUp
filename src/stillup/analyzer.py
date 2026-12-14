"""Dual-layer fault classification and incident state machine."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from stillup.collector import ProbeCycleResult, TargetProbeResult
from stillup.config import ThresholdsConfig
from stillup.storage import Measurement, Storage, parse_iso_utc


class CycleClassification(str, Enum):
    """Health classification for a single dual-layer probe cycle."""

    OK = "OK"
    DEGRADED = "DEGRADED"
    DNS_OUTAGE = "DNS_OUTAGE"
    ISP_OUTAGE = "ISP_OUTAGE"
    LOCAL_OUTAGE = "LOCAL_OUTAGE"


@dataclass(slots=True)
class CycleOutcome:
    """Evaluated status and aggregate metrics for a single probe cycle."""

    timestamp_utc: str
    classification: CycleClassification
    gateway_reachable: bool | None
    public_reachable: bool
    public_avg_rtt_ms: float | None
    public_avg_jitter_ms: float | None
    public_avg_loss_pct: float
    active_incident_id: int | None = None
    dns_reachable: bool | None = None
    dns_avg_rtt_ms: float | None = None


def _target_status(res: TargetProbeResult, thresholds: ThresholdsConfig) -> str:
    """Classify an individual target probe result for per-row storage."""
    if not res.reachable:
        return "UNREACHABLE"
    if (res.rtt_ms is not None and res.rtt_ms > thresholds.high_latency_ms) or (
        res.packet_loss_pct > thresholds.packet_loss_pct
    ):
        return "DEGRADED"
    return "OK"


def classify_cycle(cycle: ProbeCycleResult, thresholds: ThresholdsConfig) -> CycleOutcome:
    """Classify a probe cycle using dual-layer gateway + public target health."""
    gw = cycle.gateway_result
    gateway_reachable: bool | None = gw.reachable if gw is not None else None

    public_results = cycle.public_results
    reachable_public = [r for r in public_results if r.reachable]
    public_reachable = len(reachable_public) > 0

    rtts = [r.rtt_ms for r in reachable_public if r.rtt_ms is not None]
    jitters = [r.jitter_ms for r in reachable_public if r.jitter_ms is not None]
    public_avg_rtt_ms = (sum(rtts) / len(rtts)) if rtts else None
    public_avg_jitter_ms = (sum(jitters) / len(jitters)) if jitters else None
    public_avg_loss_pct = (
        sum(r.packet_loss_pct for r in public_results) / len(public_results)
        if public_results
        else 100.0
    )

    dns_results = cycle.dns_results
    dns_reachable: bool | None = None
    dns_avg_rtt_ms: float | None = None
    if dns_results:
        reachable_dns = [r for r in dns_results if r.reachable]
        dns_reachable = len(reachable_dns) > 0
        dns_rtts = [r.rtt_ms for r in reachable_dns if r.rtt_ms is not None]
        dns_avg_rtt_ms = (sum(dns_rtts) / len(dns_rtts)) if dns_rtts else None

    if not public_reachable:
        if gateway_reachable is True:
            classification = CycleClassification.ISP_OUTAGE
        else:
            classification = CycleClassification.LOCAL_OUTAGE
    elif gateway_reachable is True and dns_results and dns_reachable is False:
        classification = CycleClassification.DNS_OUTAGE
    elif (
        (public_avg_rtt_ms is not None and public_avg_rtt_ms > thresholds.high_latency_ms)
        or public_avg_loss_pct > thresholds.packet_loss_pct
    ):
        classification = CycleClassification.DEGRADED
    else:
        classification = CycleClassification.OK

    return CycleOutcome(
        timestamp_utc=cycle.timestamp_utc,
        classification=classification,
        gateway_reachable=gateway_reachable,
        public_reachable=public_reachable,
        public_avg_rtt_ms=round(public_avg_rtt_ms, 3) if public_avg_rtt_ms is not None else None,
        public_avg_jitter_ms=round(public_avg_jitter_ms, 3) if public_avg_jitter_ms is not None else None,
        public_avg_loss_pct=round(public_avg_loss_pct, 2),
        dns_reachable=dns_reachable,
        dns_avg_rtt_ms=round(dns_avg_rtt_ms, 3) if dns_avg_rtt_ms is not None else None,
    )


def _incident_type_for(classification: CycleClassification) -> str:
    if classification == CycleClassification.ISP_OUTAGE:
        return "ISP_OUTAGE"
    if classification == CycleClassification.LOCAL_OUTAGE:
        return "LOCAL_OUTAGE"
    if classification == CycleClassification.DNS_OUTAGE:
        return "DNS_OUTAGE"
    return "DEGRADED_BURST"


class ConnectionAnalyzer:
    """Stateful analyzer that persists measurements and manages incident lifecycles."""

    def __init__(self, storage: Storage, thresholds: ThresholdsConfig) -> None:
        self.storage = storage
        self.thresholds = thresholds

        self._active_incident_id: int | None = None
        self._active_incident_type: str | None = None
        self._active_started_at: str | None = None
        self._active_max_rtt_ms: float | None = None
        self._active_loss_samples: list[float] = []

        self._pending_abnormal: list[CycleOutcome] = []
        self._recovery_streak: list[CycleOutcome] = []

        self.recover_unclosed_incidents()

    @property
    def active_incident_id(self) -> int | None:
        """Return the database ID of the currently open incident, if any."""
        return self._active_incident_id

    def recover_unclosed_incidents(self) -> int:
        """Close any orphaned open incidents left behind by an unexpected termination.

        Returns the number of recovered incidents.
        """
        open_incidents = self.storage.get_open_incidents()
        if not open_incidents:
            return 0

        last_ts = self.storage.get_last_measurement_timestamp()
        recovered = 0
        for inc in open_incidents:
            ended_at = last_ts or inc.started_at
            start_dt = parse_iso_utc(inc.started_at)
            end_dt = parse_iso_utc(ended_at)
            if end_dt < start_dt:
                ended_at = inc.started_at
                duration_sec = 0.0
            else:
                duration_sec = (end_dt - start_dt).total_seconds()

            self.storage.close_incident(
                incident_id=inc.id,  # type: ignore[arg-type]
                ended_at=ended_at,
                duration_sec=round(duration_sec, 2),
                max_rtt_ms=inc.max_rtt_ms,
                avg_loss_pct=inc.avg_loss_pct,
            )
            recovered += 1
        return recovered

    def _persist_cycle_measurements(self, cycle: ProbeCycleResult, profile_id: str = "default") -> None:
        rows: list[Measurement] = []
        if cycle.gateway_result is not None:
            gw = cycle.gateway_result
            rows.append(
                Measurement(
                    timestamp_utc=cycle.timestamp_utc,
                    target=gw.target,
                    target_type="gateway",
                    rtt_ms=gw.rtt_ms,
                    jitter_ms=gw.jitter_ms,
                    packet_loss_pct=gw.packet_loss_pct,
                    status=_target_status(gw, self.thresholds),
                    profile_id=profile_id,
                )
            )
        for pub in cycle.public_results:
            rows.append(
                Measurement(
                    timestamp_utc=cycle.timestamp_utc,
                    target=pub.target,
                    target_type="public",
                    rtt_ms=pub.rtt_ms,
                    jitter_ms=pub.jitter_ms,
                    packet_loss_pct=pub.packet_loss_pct,
                    status=_target_status(pub, self.thresholds),
                    profile_id=profile_id,
                )
            )
        for dns_res in cycle.dns_results:
            rows.append(
                Measurement(
                    timestamp_utc=cycle.timestamp_utc,
                    target=dns_res.target,
                    target_type="dns",
                    rtt_ms=dns_res.rtt_ms,
                    jitter_ms=dns_res.jitter_ms,
                    packet_loss_pct=dns_res.packet_loss_pct,
                    status=_target_status(dns_res, self.thresholds),
                    profile_id=profile_id,
                )
            )
        self.storage.insert_measurements(rows)

    def _update_active_metrics(self, outcome: CycleOutcome) -> None:
        if outcome.public_avg_rtt_ms is not None:
            if self._active_max_rtt_ms is None or outcome.public_avg_rtt_ms > self._active_max_rtt_ms:
                self._active_max_rtt_ms = outcome.public_avg_rtt_ms
        self._active_loss_samples.append(outcome.public_avg_loss_pct)

    def _open_incident_from_streak(self, profile_id: str = "default") -> None:
        first = self._pending_abnormal[0]
        latest = self._pending_abnormal[-1]
        # Prefer outage classification over degraded if any cycle in the streak was an outage.
        chosen_type = _incident_type_for(latest.classification)
        for item in self._pending_abnormal:
            if item.classification in (
                CycleClassification.ISP_OUTAGE,
                CycleClassification.LOCAL_OUTAGE,
                CycleClassification.DNS_OUTAGE,
            ):
                chosen_type = _incident_type_for(item.classification)

        rtts = [o.public_avg_rtt_ms for o in self._pending_abnormal if o.public_avg_rtt_ms is not None]
        max_rtt = max(rtts) if rtts else None
        losses = [o.public_avg_loss_pct for o in self._pending_abnormal]
        avg_loss = round(sum(losses) / len(losses), 2) if losses else 0.0

        inc_id = self.storage.open_incident(
            started_at=first.timestamp_utc,
            incident_type=chosen_type,
            max_rtt_ms=max_rtt,
            avg_loss_pct=avg_loss,
            profile_id=profile_id,
        )
        self._active_incident_id = inc_id
        self._active_incident_type = chosen_type
        self._active_started_at = first.timestamp_utc
        self._active_max_rtt_ms = max_rtt
        self._active_loss_samples = losses
        self._pending_abnormal.clear()
        self._recovery_streak.clear()

    def process_cycle(self, cycle: ProbeCycleResult, profile_id: str = "default") -> CycleOutcome:
        """Persist measurements for *cycle* and advance the incident state machine."""
        self._persist_cycle_measurements(cycle, profile_id=profile_id)
        outcome = classify_cycle(cycle, self.thresholds)

        if outcome.classification == CycleClassification.OK:
            self._pending_abnormal.clear()
            if self._active_incident_id is not None:
                self._recovery_streak.append(outcome)
                if len(self._recovery_streak) >= self.thresholds.recovery_consecutive_successes:
                    ended_at = self._recovery_streak[0].timestamp_utc
                    start_dt = parse_iso_utc(self._active_started_at or ended_at)
                    end_dt = parse_iso_utc(ended_at)
                    duration_sec = max(0.0, (end_dt - start_dt).total_seconds())
                    avg_loss = (
                        round(sum(self._active_loss_samples) / len(self._active_loss_samples), 2)
                        if self._active_loss_samples
                        else 0.0
                    )
                    self.storage.close_incident(
                        incident_id=self._active_incident_id,
                        ended_at=ended_at,
                        duration_sec=round(duration_sec, 2),
                        max_rtt_ms=self._active_max_rtt_ms,
                        avg_loss_pct=avg_loss,
                    )
                    self._active_incident_id = None
                    self._active_incident_type = None
                    self._active_started_at = None
                    self._active_max_rtt_ms = None
                    self._active_loss_samples.clear()
                    self._recovery_streak.clear()
        else:
            self._recovery_streak.clear()
            if self._active_incident_id is None:
                self._pending_abnormal.append(outcome)
                if len(self._pending_abnormal) >= self.thresholds.outage_consecutive_failures:
                    self._open_incident_from_streak(profile_id=profile_id)
            else:
                self._update_active_metrics(outcome)
                new_type = _incident_type_for(outcome.classification)
                # Escalate DEGRADED_BURST to ISP_OUTAGE/LOCAL_OUTAGE/DNS_OUTAGE if connectivity drops mid-incident.
                if self._active_incident_type == "DEGRADED_BURST" and new_type in (
                    "ISP_OUTAGE",
                    "LOCAL_OUTAGE",
                    "DNS_OUTAGE",
                ):
                    self._active_incident_type = new_type
                avg_loss = (
                    round(sum(self._active_loss_samples) / len(self._active_loss_samples), 2)
                    if self._active_loss_samples
                    else 0.0
                )
                self.storage.update_incident(
                    incident_id=self._active_incident_id,
                    incident_type=self._active_incident_type,
                    max_rtt_ms=self._active_max_rtt_ms,
                    avg_loss_pct=avg_loss,
                )

        outcome.active_incident_id = self._active_incident_id
        return outcome
