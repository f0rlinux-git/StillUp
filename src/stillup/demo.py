"""Synthetic 24-hour dataset generator for StillUp demos and report previews."""

from __future__ import annotations

import math
import random
from datetime import datetime, timedelta, timezone

from stillup.analyzer import ConnectionAnalyzer
from stillup.collector import ProbeCycleResult, TargetProbeResult
from stillup.config import ThresholdsConfig
from stillup.storage import Incident, Measurement, Storage


def generate_demo_dataset(
    end_utc: datetime | None = None,
    seed: int = 42,
) -> tuple[list[Measurement], list[Incident], datetime, datetime]:
    """Generate a realistic 24-hour synthetic dataset (60s cadence, 1,440 cycles).

    Includes:
    - Baseline public latency ~18-25ms and local gateway ~1.5-2.8ms
    - 2 ISP outages (~12 min morning drop, ~18 min afternoon drop)
    - 1 brief local router/Wi-Fi outage (~5 min)
    - 1 evening degraded latency/loss burst (~45 min, 135-240ms, 10-35% loss)

    Runs through the real ConnectionAnalyzer state machine so generated incidents
    match production classification and duration logic.
    """
    rng = random.Random(seed)
    end_dt = (end_utc or datetime.now(timezone.utc)).replace(second=0, microsecond=0)
    total_minutes = 24 * 60
    start_dt = end_dt - timedelta(minutes=total_minutes - 1)

    storage = Storage(":memory:")
    try:
        thresholds = ThresholdsConfig(
            high_latency_ms=100.0,
            packet_loss_pct=5.0,
            outage_consecutive_failures=3,
            recovery_consecutive_successes=2,
        )
        analyzer = ConnectionAnalyzer(storage=storage, thresholds=thresholds)

        # Event windows in minute offsets [start_idx, end_idx)
        isp_outage_1 = (255, 267)      # 12 min
        local_outage = (590, 595)      # 5 min
        isp_outage_2 = (860, 878)      # 18 min
        degraded_burst = (1120, 1205)  # 85 min evening congestion

        for idx in range(total_minutes):
            ts = (start_dt + timedelta(minutes=idx)).isoformat()
            diurnal = 2.2 * math.sin((idx / total_minutes) * 2.0 * math.pi - 1.2)

            in_isp_outage = (isp_outage_1[0] <= idx < isp_outage_1[1]) or (
                isp_outage_2[0] <= idx < isp_outage_2[1]
            )
            in_local_outage = local_outage[0] <= idx < local_outage[1]
            in_degraded = degraded_burst[0] <= idx < degraded_burst[1]

            if in_local_outage:
                gw_result = TargetProbeResult(
                    target="192.168.1.1",
                    target_type="gateway",
                    reachable=False,
                    rtt_ms=None,
                    jitter_ms=None,
                    packet_loss_pct=100.0,
                    probe_method="icmp",
                )
            else:
                gw_rtt = round(1.9 + rng.uniform(-0.4, 0.9), 2)
                gw_jitter = round(rng.uniform(0.15, 0.75), 2)
                gw_result = TargetProbeResult(
                    target="192.168.1.1",
                    target_type="gateway",
                    reachable=True,
                    rtt_ms=gw_rtt,
                    jitter_ms=gw_jitter,
                    packet_loss_pct=0.0,
                    probe_method="icmp",
                )

            public_results: list[TargetProbeResult] = []
            for target_idx, target in enumerate(("1.1.1.1", "8.8.8.8")):
                if in_isp_outage or in_local_outage:
                    public_results.append(
                        TargetProbeResult(
                            target=target,
                            target_type="public",
                            reachable=False,
                            rtt_ms=None,
                            jitter_ms=None,
                            packet_loss_pct=100.0,
                            probe_method="icmp",
                        )
                    )
                elif in_degraded:
                    # Bell-shaped congestion spike peaking around ~220ms.
                    progress = (idx - degraded_burst[0]) / max(1, degraded_burst[1] - degraded_burst[0])
                    envelope = math.sin(progress * math.pi)
                    rtt = round(130.0 + 95.0 * envelope + rng.uniform(-12.0, 22.0) + target_idx * 4.0, 2)
                    jitter = round(14.0 + 18.0 * envelope + rng.uniform(0.0, 8.0), 2)
                    loss = round(min(35.0, max(8.0, 12.0 + 20.0 * envelope + rng.uniform(-3.0, 5.0))), 1)
                    public_results.append(
                        TargetProbeResult(
                            target=target,
                            target_type="public",
                            reachable=True,
                            rtt_ms=rtt,
                            jitter_ms=jitter,
                            packet_loss_pct=loss,
                            probe_method="icmp",
                        )
                    )
                else:
                    base = 19.5 if target_idx == 0 else 22.0
                    # Occasional minor single-sample blip that shouldn't trigger an outage
                    blip = 14.0 if rng.random() < 0.015 else 0.0
                    rtt = round(max(12.0, base + diurnal + rng.uniform(-2.2, 3.1) + blip), 2)
                    jitter = round(rng.uniform(0.6, 3.2) + (blip * 0.25), 2)
                    public_results.append(
                        TargetProbeResult(
                            target=target,
                            target_type="public",
                            reachable=True,
                            rtt_ms=rtt,
                            jitter_ms=jitter,
                            packet_loss_pct=0.0,
                            probe_method="icmp",
                        )
                    )

            analyzer.process_cycle(
                ProbeCycleResult(
                    timestamp_utc=ts,
                    gateway_result=gw_result,
                    public_results=public_results,
                )
            )

        measurements = storage.get_measurements()
        incidents = storage.get_incidents()
        return measurements, incidents, start_dt, end_dt
    finally:
        storage.close()
