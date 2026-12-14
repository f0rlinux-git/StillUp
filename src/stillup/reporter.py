"""Dark-themed Matplotlib dashboard and Markdown/HTML outage report generator."""

from __future__ import annotations

import base64
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from jinja2 import BaseLoader, Environment
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyBboxPatch, Patch

from stillup import __version__
from stillup.storage import Incident, Measurement, parse_iso_utc

# StillUp OLED Dark UI Palette (aligned with design-system/stillup/MASTER.md & styles.css)
BG_CANVAS = "#0F172A"
BG_CARD = "#1B2336"
BG_ELEVATED = "#1E293B"
BORDER_COLOR = "#334155"
BORDER_STRONG = "#475569"
GRID_COLOR = "#253147"
TEXT_PRIMARY = "#F8FAFC"
TEXT_SECONDARY = "#CBD5E1"
TEXT_MUTED = "#94A3B8"
ACCENT_SKY = "#38BDF8"
ACCENT_BLUE = ACCENT_SKY
ACCENT_GREEN = "#22C55E"
ACCENT_GREEN_TEXT = "#4ADE80"
ACCENT_VIOLET = "#A78BFA"
ACCENT_AMBER = "#F59E0B"
ACCENT_RED = "#EF4444"
ACCENT_RED_TEXT = "#F87171"
ACCENT_ORANGE = "#F97316"
ACCENT_PURPLE = "#A855F7"
ACCENT_PURPLE_TEXT = "#C084FC"


@dataclass(slots=True)
class ReportSummary:
    """Computed aggregate KPIs for a reporting window."""

    start_utc: datetime
    end_utc: datetime
    total_cycles: int
    uptime_pct: float
    avg_latency_ms: float | None
    p95_latency_ms: float | None
    avg_jitter_ms: float | None
    avg_loss_pct: float
    total_incidents: int
    outage_count: int
    isp_outage_count: int
    local_outage_count: int
    degraded_count: int
    total_downtime_sec: float
    p99_latency_ms: float | None = None
    dns_outage_count: int = 0


@dataclass(slots=True)
class GeneratedReport:
    """Paths and summary produced by a report generation run."""

    png_path: Path
    markdown_path: Path
    html_path: Path
    summary: ReportSummary


def _resolve_logo_path() -> Path | None:
    """Locate the StillUp logo PNG for both editable and PyInstaller frozen builds."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        bundled = Path(meipass) / "stillup" / "web" / "logo.png"
        if bundled.is_file():
            return bundled
    local = Path(__file__).resolve().parent / "web" / "logo.png"
    return local if local.is_file() else None


def _logo_data_uri() -> str:
    """Return a base64 data URI for the StillUp logo, or empty string if missing."""
    logo_path = _resolve_logo_path()
    if logo_path is None:
        return ""
    try:
        encoded = base64.b64encode(logo_path.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{encoded}"
    except OSError:
        return ""


def format_duration(seconds: float | None) -> str:
    """Format a duration in seconds into a concise human-readable string."""
    if seconds is None:
        return "Ongoing"
    total = int(round(max(0.0, seconds)))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours}h {minutes:02d}m {secs:02d}s"
    if minutes > 0:
        return f"{minutes}m {secs:02d}s"
    return f"{secs}s"


def _percentile(values: Sequence[float], pct: float) -> float | None:
    if not values:
        return None
    sorted_vals = sorted(values)
    idx = (len(sorted_vals) - 1) * (pct / 100.0)
    lo = int(idx)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _aggregate_series(
    measurements: Sequence[Measurement],
) -> tuple[
    list[datetime],
    list[float | None],
    list[float | None],
    list[float | None],
    list[float],
]:
    """Aggregate per-target measurements into per-cycle public & gateway time series."""
    by_ts: dict[str, list[Measurement]] = defaultdict(list)
    for m in measurements:
        by_ts[m.timestamp_utc].append(m)

    timestamps: list[datetime] = []
    pub_rtts: list[float | None] = []
    pub_jitters: list[float | None] = []
    gw_rtts: list[float | None] = []
    pub_losses: list[float] = []

    for ts_str in sorted(by_ts.keys()):
        rows = by_ts[ts_str]
        pub_rows = [r for r in rows if r.target_type == "public"]
        gw_rows = [r for r in rows if r.target_type == "gateway"]

        timestamps.append(parse_iso_utc(ts_str))

        valid_pub_rtts = [r.rtt_ms for r in pub_rows if r.rtt_ms is not None]
        valid_pub_jit = [r.jitter_ms for r in pub_rows if r.jitter_ms is not None]
        valid_gw_rtts = [r.rtt_ms for r in gw_rows if r.rtt_ms is not None]

        pub_rtts.append(sum(valid_pub_rtts) / len(valid_pub_rtts) if valid_pub_rtts else None)
        pub_jitters.append(sum(valid_pub_jit) / len(valid_pub_jit) if valid_pub_jit else None)
        gw_rtts.append(sum(valid_gw_rtts) / len(valid_gw_rtts) if valid_gw_rtts else None)
        pub_losses.append(
            sum(r.packet_loss_pct for r in pub_rows) / len(pub_rows) if pub_rows else 0.0
        )

    return timestamps, pub_rtts, pub_jitters, gw_rtts, pub_losses


def compute_summary(
    measurements: Sequence[Measurement],
    incidents: Sequence[Incident],
    start_utc: datetime,
    end_utc: datetime,
) -> ReportSummary:
    """Compute high-level KPIs from measurements and incidents."""
    timestamps, pub_rtts, pub_jitters, _, pub_losses = _aggregate_series(measurements)
    total_cycles = len(timestamps)

    valid_rtts = [r for r in pub_rtts if r is not None]
    valid_jitters = [j for j in pub_jitters if j is not None]

    avg_latency = round(sum(valid_rtts) / len(valid_rtts), 2) if valid_rtts else None
    p95_val = _percentile(valid_rtts, 95.0)
    p95_latency = round(p95_val, 2) if p95_val is not None else None
    p99_val = _percentile(valid_rtts, 99.0)
    p99_latency = round(p99_val, 2) if p99_val is not None else None
    avg_jitter = round(sum(valid_jitters) / len(valid_jitters), 2) if valid_jitters else None
    avg_loss = round(sum(pub_losses) / len(pub_losses), 2) if pub_losses else 0.0

    isp_count = sum(1 for i in incidents if i.incident_type == "ISP_OUTAGE")
    local_count = sum(1 for i in incidents if i.incident_type == "LOCAL_OUTAGE")
    dns_count = sum(1 for i in incidents if i.incident_type == "DNS_OUTAGE")
    degraded_count = sum(1 for i in incidents if i.incident_type == "DEGRADED_BURST")
    outage_count = isp_count + local_count + dns_count

    total_downtime = 0.0
    for inc in incidents:
        if inc.incident_type in ("ISP_OUTAGE", "LOCAL_OUTAGE", "DNS_OUTAGE"):
            if inc.duration_sec is not None:
                total_downtime += inc.duration_sec
            else:
                inc_start = parse_iso_utc(inc.started_at)
                total_downtime += max(0.0, (end_utc - inc_start).total_seconds())

    window_sec = max(1.0, (end_utc - start_utc).total_seconds())
    if total_cycles > 0:
        # Compute uptime from outage downtime vs observed window (or reachable cycles if no incidents).
        if outage_count > 0:
            uptime_pct = max(0.0, min(100.0, (1.0 - total_downtime / window_sec) * 100.0))
        else:
            healthy_cycles = sum(1 for r in pub_rtts if r is not None)
            uptime_pct = (healthy_cycles / total_cycles) * 100.0
    else:
        uptime_pct = 0.0

    return ReportSummary(
        start_utc=start_utc,
        end_utc=end_utc,
        total_cycles=total_cycles,
        uptime_pct=round(uptime_pct, 2),
        avg_latency_ms=avg_latency,
        p95_latency_ms=p95_latency,
        avg_jitter_ms=avg_jitter,
        avg_loss_pct=avg_loss,
        total_incidents=len(incidents),
        outage_count=outage_count,
        isp_outage_count=isp_count,
        local_outage_count=local_count,
        degraded_count=degraded_count,
        total_downtime_sec=round(total_downtime, 1),
        p99_latency_ms=p99_latency,
        dns_outage_count=dns_count,
    )


def _draw_kpi_card(
    ax: plt.Axes,
    x0: float,
    width: float,
    label: str,
    value: str,
    subtext: str,
    accent: str,
) -> None:
    """Draw a rounded OLED Dark KPI summary card inside the top header axes."""
    card = FancyBboxPatch(
        (x0, 0.04),
        width,
        0.92,
        boxstyle="round,pad=0.0,rounding_size=0.016",
        facecolor=BG_CARD,
        edgecolor=BORDER_COLOR,
        linewidth=1.1,
        transform=ax.transAxes,
        clip_on=False,
    )
    ax.add_patch(card)

    # Left vertical accent stripe
    ax.plot(
        [x0 + 0.008, x0 + 0.008],
        [0.16, 0.84],
        color=accent,
        linewidth=3.4,
        solid_capstyle="round",
        transform=ax.transAxes,
        clip_on=False,
    )
    ax.text(
        x0 + 0.022,
        0.72,
        label.upper(),
        color=TEXT_MUTED,
        fontsize=8.2,
        fontweight="bold",
        transform=ax.transAxes,
    )
    ax.text(
        x0 + 0.022,
        0.39,
        value,
        color=TEXT_PRIMARY,
        fontsize=14.8,
        fontweight="bold",
        fontfamily="DejaVu Sans Mono",
        transform=ax.transAxes,
    )
    ax.text(
        x0 + 0.022,
        0.14,
        subtext,
        color=TEXT_SECONDARY,
        fontsize=7.8,
        transform=ax.transAxes,
    )


def _render_dashboard_png(
    output_path: Path,
    measurements: Sequence[Measurement],
    incidents: Sequence[Incident],
    summary: ReportSummary,
    high_latency_ms: float,
    sla_target_pct: float = 99.5,
    generated_at: datetime | None = None,
) -> None:
    """Render a high-DPI OLED Dark UI-matched PNG dashboard."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": BORDER_COLOR,
            "axes.labelcolor": TEXT_MUTED,
            "xtick.color": TEXT_MUTED,
            "ytick.color": TEXT_MUTED,
        }
    )

    fig = plt.figure(figsize=(14.4, 8.8), dpi=180, facecolor=BG_CANVAS)
    gs = fig.add_gridspec(
        nrows=4,
        ncols=1,
        height_ratios=[0.68, 1.05, 3.25, 1.50],
        hspace=0.38,
        left=0.062,
        right=0.938,
        top=0.945,
        bottom=0.09,
    )

    # Row 0: Branded Header + SLA Pill Badge
    ax_header = fig.add_subplot(gs[0])
    ax_header.set_facecolor(BG_CANVAS)
    ax_header.set_xlim(0.0, 1.0)
    ax_header.set_ylim(0.0, 1.0)
    ax_header.axis("off")

    title_x = 0.0
    logo_path = _resolve_logo_path()
    if logo_path is not None:
        try:
            logo_arr = mpimg.imread(str(logo_path))
            imagebox = OffsetImage(logo_arr, zoom=0.19)
            ab = AnnotationBbox(
                imagebox,
                (0.0, 0.52),
                xycoords=ax_header.transAxes,
                box_alignment=(0.0, 0.5),
                frameon=False,
                pad=0.0,
            )
            ax_header.add_artist(ab)
            title_x = 0.052
        except OSError:
            title_x = 0.0

    ax_header.text(
        title_x,
        0.68,
        "StillUp  •  Internet Stability & Outage Report",
        color=TEXT_PRIMARY,
        fontsize=16.5,
        fontweight="bold",
        transform=ax_header.transAxes,
    )
    window_str = (
        f"Window: {summary.start_utc.strftime('%Y-%m-%d %H:%M UTC')}  →  "
        f"{summary.end_utc.strftime('%Y-%m-%d %H:%M UTC')}   |   "
        f"Samples: {summary.total_cycles:,}   |   Dual-Layer & DNS Telemetry"
    )
    ax_header.text(
        title_x,
        0.18,
        window_str,
        color=TEXT_MUTED,
        fontsize=9.2,
        transform=ax_header.transAxes,
    )

    sla_met = summary.uptime_pct >= sla_target_pct
    pill_fill = "#143326" if sla_met else "#351822"
    pill_edge = ACCENT_GREEN if sla_met else ACCENT_RED
    pill_text_color = ACCENT_GREEN_TEXT if sla_met else ACCENT_RED_TEXT
    pill_label = (
        f"● SLA MET  (≥ {sla_target_pct:.1f}%)"
        if sla_met
        else f"● SLA BREACH  (< {sla_target_pct:.1f}%)"
    )
    sla_pill = FancyBboxPatch(
        (0.79, 0.22),
        0.21,
        0.58,
        boxstyle="round,pad=0.0,rounding_size=0.08",
        facecolor=pill_fill,
        edgecolor=pill_edge,
        linewidth=1.2,
        transform=ax_header.transAxes,
        clip_on=False,
    )
    ax_header.add_patch(sla_pill)
    ax_header.text(
        0.895,
        0.51,
        pill_label,
        color=pill_text_color,
        fontsize=9.0,
        fontweight="bold",
        fontfamily="DejaVu Sans Mono",
        ha="center",
        va="center",
        transform=ax_header.transAxes,
    )

    # Row 1: KPI Cards
    ax_kpi = fig.add_subplot(gs[1])
    ax_kpi.set_facecolor(BG_CANVAS)
    ax_kpi.axis("off")

    uptime_accent = (
        ACCENT_GREEN
        if sla_met
        else (ACCENT_AMBER if summary.uptime_pct >= 97.0 else ACCENT_RED)
    )
    lat_str = (
        f"{summary.avg_latency_ms:.1f} / {summary.p95_latency_ms:.1f} ms"
        if summary.avg_latency_ms is not None and summary.p95_latency_ms is not None
        else "N/A"
    )
    p99_part = f"P99: {summary.p99_latency_ms:.1f} ms" if summary.p99_latency_ms is not None else "P99: N/A"
    jit_str = f"{summary.avg_jitter_ms:.2f} ms" if summary.avg_jitter_ms is not None else "N/A"
    dns_part = f"  •  DNS: {summary.dns_outage_count}" if summary.dns_outage_count > 0 else ""
    outage_sub = (
        f"ISP: {summary.isp_outage_count}  •  Local: {summary.local_outage_count}"
        f"{dns_part}  •  {format_duration(summary.total_downtime_sec)}"
    )
    outage_val = f"{summary.outage_count} Outage{'s' if summary.outage_count != 1 else ''}"

    cards = [
        (
            "Uptime & SLA",
            f"{summary.uptime_pct:.2f}%",
            f"SLA Target: {sla_target_pct:.1f}%  •  Loss: {summary.avg_loss_pct:.2f}%",
            uptime_accent,
        ),
        (
            "Avg / P95 Latency",
            lat_str,
            f"{p99_part}  •  Threshold: {high_latency_ms:.0f} ms",
            ACCENT_SKY,
        ),
        ("Avg Jitter", jit_str, "Mean consecutive delta", ACCENT_VIOLET),
        (
            "Outages & Downtime",
            outage_val,
            outage_sub,
            ACCENT_RED if summary.outage_count > 0 else ACCENT_GREEN,
        ),
    ]
    gap = 0.018
    card_w = (1.0 - gap * 3) / 4.0
    for idx, (lbl, val, sub, acc) in enumerate(cards):
        _draw_kpi_card(ax_kpi, idx * (card_w + gap), card_w, lbl, val, sub, acc)

    # Row 2 & Row 3: Time Series Panels
    ax_lat = fig.add_subplot(gs[2])
    ax_loss = fig.add_subplot(gs[3], sharex=ax_lat)
    ax_jit = ax_loss.twinx()

    for ax in (ax_lat, ax_loss):
        ax.set_facecolor(BG_CARD)
        ax.grid(True, color=GRID_COLOR, linestyle="-", linewidth=0.7, alpha=0.85)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        if ax is ax_lat:
            ax.spines["right"].set_visible(False)
        else:
            ax.spines["right"].set_color(BORDER_COLOR)
        ax.spines["left"].set_color(BORDER_COLOR)
        ax.spines["bottom"].set_color(BORDER_COLOR)

    ax_jit.spines["top"].set_visible(False)
    ax_jit.spines["left"].set_visible(False)
    ax_jit.spines["bottom"].set_visible(False)
    ax_jit.spines["right"].set_color(BORDER_COLOR)

    timestamps, pub_rtts, pub_jitters, gw_rtts, pub_losses = _aggregate_series(measurements)

    if timestamps:
        # Matplotlib treats NaN as a line gap, cleanly breaking lines during outages.
        pub_y = [float("nan") if r is None else r for r in pub_rtts]
        gw_y = [float("nan") if r is None else r for r in gw_rtts]
        jit_y = [float("nan") if j is None else j for j in pub_jitters]
        jit_lo = [
            float("nan") if (r is None or j is None) else max(0.0, r - j)
            for r, j in zip(pub_rtts, pub_jitters)
        ]
        jit_hi = [
            float("nan") if (r is None or j is None) else (r + j)
            for r, j in zip(pub_rtts, pub_jitters)
        ]

        ax_lat.fill_between(
            timestamps,
            0.0,
            pub_y,
            color=ACCENT_SKY,
            alpha=0.08,
            linewidth=0,
        )
        ax_lat.fill_between(
            timestamps,
            jit_lo,
            jit_hi,
            color=ACCENT_SKY,
            alpha=0.16,
            label="Jitter Band (±1x)",
        )
        ax_lat.plot(
            timestamps,
            pub_y,
            color=ACCENT_SKY,
            linewidth=1.7,
            label="Public Avg RTT (ms)",
        )
        if any(r is not None for r in gw_rtts):
            ax_lat.plot(
                timestamps,
                gw_y,
                color=ACCENT_GREEN,
                linewidth=1.15,
                alpha=0.90,
                label="Gateway RTT (ms)",
            )
        ax_lat.axhline(
            high_latency_ms,
            color=ACCENT_AMBER,
            linestyle="--",
            linewidth=1.1,
            alpha=0.90,
            label=f"Threshold ({high_latency_ms:.0f} ms)",
        )

        # Outage & Degraded vertical bands
        seen_isp = False
        seen_local = False
        seen_dns = False
        seen_deg = False
        for inc in incidents:
            s_dt = parse_iso_utc(inc.started_at)
            e_dt = parse_iso_utc(inc.ended_at) if inc.ended_at else summary.end_utc
            if e_dt <= s_dt:
                continue
            if inc.incident_type == "ISP_OUTAGE":
                ax_lat.axvspan(s_dt, e_dt, color=ACCENT_RED, alpha=0.22)
                ax_loss.axvspan(s_dt, e_dt, color=ACCENT_RED, alpha=0.16)
                seen_isp = True
            elif inc.incident_type == "LOCAL_OUTAGE":
                ax_lat.axvspan(s_dt, e_dt, color=ACCENT_ORANGE, alpha=0.24, hatch="///")
                ax_loss.axvspan(s_dt, e_dt, color=ACCENT_ORANGE, alpha=0.18, hatch="///")
                seen_local = True
            elif inc.incident_type == "DNS_OUTAGE":
                ax_lat.axvspan(s_dt, e_dt, color=ACCENT_PURPLE, alpha=0.22, hatch="\\\\\\")
                ax_loss.axvspan(s_dt, e_dt, color=ACCENT_PURPLE, alpha=0.16, hatch="\\\\\\")
                seen_dns = True
            elif inc.incident_type == "DEGRADED_BURST":
                ax_lat.axvspan(s_dt, e_dt, color=ACCENT_AMBER, alpha=0.11)
                seen_deg = True

        handles, labels = ax_lat.get_legend_handles_labels()
        if seen_isp:
            handles.append(Patch(facecolor=ACCENT_RED, alpha=0.35, edgecolor=ACCENT_RED))
            labels.append("ISP Outage")
        if seen_local:
            handles.append(Patch(facecolor=ACCENT_ORANGE, alpha=0.35, edgecolor=ACCENT_ORANGE, hatch="///"))
            labels.append("Local Outage")
        if seen_dns:
            handles.append(Patch(facecolor=ACCENT_PURPLE, alpha=0.35, edgecolor=ACCENT_PURPLE, hatch="\\\\\\"))
            labels.append("DNS Outage")
        if seen_deg:
            handles.append(Patch(facecolor=ACCENT_AMBER, alpha=0.24, edgecolor=ACCENT_AMBER))
            labels.append("Degraded Burst")

        ax_lat.legend(
            handles,
            labels,
            loc="lower left",
            bbox_to_anchor=(0.0, 1.03),
            ncol=min(8, len(labels)),
            frameon=False,
            fontsize=8.2,
            labelcolor=TEXT_SECONDARY,
            handlelength=1.5,
            columnspacing=1.1,
        )

        # Packet loss bar chart
        if len(timestamps) >= 2:
            span_days = (timestamps[-1] - timestamps[0]).total_seconds() / 86400.0
            bar_width = max(span_days / max(len(timestamps), 1) * 0.85, 0.0003)
        else:
            bar_width = 0.001

        bar_colors = [
            ACCENT_RED if loss >= 50.0 else (ACCENT_AMBER if loss > 0.0 else GRID_COLOR)
            for loss in pub_losses
        ]
        ax_loss.bar(timestamps, pub_losses, width=bar_width, color=bar_colors, align="center", alpha=0.9)

        # Jitter overlay on twin right axis
        if any(j is not None for j in pub_jitters):
            ax_jit.plot(
                timestamps,
                jit_y,
                color=ACCENT_VIOLET,
                linewidth=1.25,
                alpha=0.92,
                label="Jitter (ms)",
            )

        ax_loss.set_xlim(summary.start_utc, summary.end_utc)
    else:
        ax_lat.text(
            0.5,
            0.5,
            "No measurement data recorded in this time window",
            color=TEXT_MUTED,
            fontsize=11,
            ha="center",
            va="center",
            transform=ax_lat.transAxes,
        )

    ax_lat.set_ylabel("Latency (ms)", fontsize=9.5, fontweight="bold")
    ax_lat.set_ylim(bottom=0)
    ax_lat.tick_params(labelbottom=False)
    ax_lat.xaxis.offsetText.set_visible(False)

    ax_loss.set_ylabel("Packet Loss (%)", fontsize=9.5, fontweight="bold")
    ax_loss.set_ylim(0, 105)
    ax_loss.set_yticks([0, 25, 50, 75, 100])
    ax_loss.set_xlabel("Time (UTC)", fontsize=9.5, fontweight="bold")

    ax_jit.set_ylabel("Jitter (ms)", fontsize=9.0, fontweight="bold", color=ACCENT_VIOLET)
    ax_jit.set_ylim(bottom=0)
    ax_jit.tick_params(axis="y", colors=TEXT_MUTED)

    loss_legend_handles = [
        Patch(facecolor=ACCENT_RED, alpha=0.85, label="Packet Loss (%)"),
        Line2D([0], [0], color=ACCENT_VIOLET, linewidth=1.5, label="Jitter (ms)"),
    ]
    ax_loss.legend(
        handles=loss_legend_handles,
        loc="lower left",
        bbox_to_anchor=(0.0, 1.03),
        ncol=2,
        frameon=False,
        fontsize=8.2,
        labelcolor=TEXT_SECONDARY,
        handlelength=1.5,
        columnspacing=1.2,
    )

    locator = mdates.AutoDateLocator(minticks=5, maxticks=10)
    formatter = mdates.ConciseDateFormatter(locator)
    ax_loss.xaxis.set_major_locator(locator)
    ax_loss.xaxis.set_major_formatter(formatter)

    gen_ts = generated_at or datetime.now(timezone.utc)
    fig.text(
        0.062,
        0.022,
        f"StillUp v{__version__}  •  Privacy-First Connectivity Telemetry (No Public IP / SSID Logged)",
        color="#64748B",
        fontsize=8.0,
    )
    fig.text(
        0.938,
        0.022,
        f"Generated {gen_ts.strftime('%Y-%m-%d %H:%M UTC')}",
        color="#64748B",
        fontsize=8.0,
        ha="right",
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180, facecolor=BG_CANVAS)
    plt.close(fig)


_MARKDOWN_TEMPLATE = """# StillUp Stability & Outage Report

- **Window (UTC):** `{{ start_utc }}` to `{{ end_utc }}`
- **Probe Cycles:** {{ total_cycles }}
- **Uptime:** {{ "%.2f"|format(uptime_pct) }}% (SLA Target: {{ "%.1f"|format(sla_target_pct) }}% — {{ "SLA MET" if sla_met else "SLA BREACH" }})
- **Avg / P95 / P99 Latency:** {{ avg_latency_str }} / {{ p95_latency_str }} / {{ p99_latency_str }}
- **Avg Jitter:** {{ avg_jitter_str }}
- **Avg Packet Loss:** {{ "%.2f"|format(avg_loss_pct) }}%
- **Total Outages:** {{ outage_count }} (ISP: {{ isp_outage_count }}, Local: {{ local_outage_count }}, DNS: {{ dns_outage_count }})
- **Total Downtime:** {{ total_downtime_str }}

![StillUp Dashboard]({{ png_filename }})

## Incident Log

{% if incidents %}
| Start Time (UTC) | End Time (UTC) | Duration | Type | Peak Latency | Avg Loss |
| --- | --- | --- | --- | --- | --- |
{% for inc in incidents -%}
| {{ inc.started_at }} | {{ inc.ended_at }} | {{ inc.duration }} | `{{ inc.incident_type }}` | {{ inc.max_rtt }} | {{ inc.avg_loss }} |
{% endfor %}
{% else %}
No incidents were recorded during this window.
{% endif %}

---
*Generated by StillUp v{{ version }} by [f0rlinux](https://github.com/f0rlinux-git)*
"""

_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StillUp Outage Report</title>
  <style>
    :root {
      color-scheme: dark;
      --bg-canvas: #0F172A;
      --bg-surface: #1B2336;
      --bg-elevated: #1E293B;
      --border-subtle: rgba(148, 163, 184, 0.18);
      --border-strong: #475569;
      --text-primary: #F8FAFC;
      --text-secondary: #CBD5E1;
      --text-muted: #94A3B8;
      --sky: #38BDF8;
      --green: #22C55E;
      --green-text: #4ADE80;
      --violet: #A78BFA;
      --amber: #F59E0B;
      --amber-text: #FBBF24;
      --red: #EF4444;
      --red-text: #F87171;
      --orange: #F97316;
      --orange-text: #FB923C;
      --purple: #A855F7;
      --purple-text: #C084FC;
      --font-sans: 'Fira Sans', 'Segoe UI', system-ui, -apple-system, sans-serif;
      --font-mono: 'Fira Code', 'Cascadia Code', Consolas, ui-monospace, monospace;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 28px 20px 36px;
      background: var(--bg-canvas);
      color: var(--text-primary);
      font-family: var(--font-sans);
      font-size: 14px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }
    .mono {
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
    }
    .container { max-width: 1160px; margin: 0 auto; }
    .report-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
      padding-bottom: 18px;
      margin-bottom: 20px;
      border-bottom: 1px solid var(--border-subtle);
    }
    .brand-wrap {
      display: flex;
      align-items: center;
      gap: 14px;
    }
    .brand-logo {
      width: 40px;
      height: 40px;
      border-radius: 10px;
      flex-shrink: 0;
    }
    h1 { margin: 0 0 2px; font-size: 21px; font-weight: 700; letter-spacing: -0.01em; }
    h2 { margin: 24px 0 12px; font-size: 15px; font-weight: 600; color: var(--text-primary); }
    .subtitle { color: var(--text-muted); font-size: 13px; }
    .header-actions {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .sla-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      font-family: var(--font-mono);
    }
    .sla-met {
      background: rgba(34, 197, 94, 0.16);
      color: var(--green-text);
      border: 1px solid rgba(34, 197, 94, 0.42);
    }
    .sla-breach {
      background: rgba(239, 68, 68, 0.16);
      color: var(--red-text);
      border: 1px solid rgba(239, 68, 68, 0.45);
    }
    .btn-print {
      background: var(--green);
      color: #0F172A;
      border: none;
      border-radius: 8px;
      padding: 7px 14px;
      font-size: 12.5px;
      font-weight: 600;
      font-family: var(--font-sans);
      cursor: pointer;
    }
    .btn-print:hover { opacity: 0.92; }
    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 14px;
      margin-bottom: 20px;
    }
    .kpi {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-left: 3px solid var(--sky);
      border-radius: 10px;
      padding: 14px 16px;
    }
    .kpi-uptime { border-left-color: {{ '#22C55E' if sla_met else '#EF4444' }}; }
    .kpi-latency { border-left-color: var(--sky); }
    .kpi-jitter { border-left-color: var(--violet); }
    .kpi-outages { border-left-color: {{ '#EF4444' if outage_count > 0 else '#22C55E' }}; }
    .kpi-label {
      color: var(--text-muted);
      font-size: 11.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .kpi-value {
      font-size: 22px;
      font-weight: 700;
      margin-top: 4px;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
    }
    .kpi-sub { color: var(--text-secondary); font-size: 12px; margin-top: 3px; }
    .chart-box {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 12px;
      margin-bottom: 24px;
    }
    .chart-box img { width: 100%; height: auto; display: block; border-radius: 8px; }
    .table-card {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      overflow: hidden;
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    th, td {
      padding: 10px 14px;
      text-align: left;
      border-bottom: 1px solid var(--border-subtle);
      font-size: 13px;
    }
    th {
      background: var(--bg-elevated);
      color: var(--text-muted);
      font-weight: 600;
      font-size: 11.5px;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }
    tr:last-child td { border-bottom: none; }
    .badge {
      display: inline-flex;
      align-items: center;
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 600;
      font-family: var(--font-mono);
    }
    .badge-ISP_OUTAGE {
      background: rgba(239, 68, 68, 0.18);
      color: var(--red-text);
      border: 1px solid rgba(239, 68, 68, 0.42);
    }
    .badge-LOCAL_OUTAGE {
      background: rgba(249, 115, 22, 0.18);
      color: var(--orange-text);
      border: 1px solid rgba(249, 115, 22, 0.42);
    }
    .badge-DNS_OUTAGE {
      background: rgba(168, 85, 247, 0.18);
      color: var(--purple-text);
      border: 1px solid rgba(168, 85, 247, 0.42);
    }
    .badge-DEGRADED_BURST {
      background: rgba(245, 158, 11, 0.16);
      color: var(--amber-text);
      border: 1px solid rgba(245, 158, 11, 0.4);
    }
    .footer {
      margin-top: 24px;
      padding-top: 14px;
      border-top: 1px solid var(--border-subtle);
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      font-size: 12px;
      color: var(--text-muted);
    }
    .footer a { color: var(--sky); text-decoration: none; }
    .footer a:hover { text-decoration: underline; }
    @media print {
      :root { color-scheme: light; }
      body { background: #FFFFFF; color: #0F172A; padding: 0; }
      .btn-print { display: none; }
      .kpi, .chart-box, .table-card {
        background: #FFFFFF;
        border-color: #CBD5E1;
      }
      th { background: #F1F5F9; color: #334155; }
      td, th { border-bottom-color: #E2E8F0; }
      .subtitle, .kpi-label, .kpi-sub, .footer { color: #475569; }
    }
  </style>
</head>
<body>
  <div class="container">
    <header class="report-header">
      <div class="brand-wrap">
        {% if logo_data_uri %}
        <img class="brand-logo" src="{{ logo_data_uri }}" alt="StillUp" />
        {% endif %}
        <div>
          <h1>StillUp Internet Stability &amp; Outage Report</h1>
          <div class="subtitle mono">Window (UTC): {{ start_utc }} &rarr; {{ end_utc }} &bull; {{ total_cycles }} probe cycles</div>
        </div>
      </div>
      <div class="header-actions">
        <span class="sla-pill {{ 'sla-met' if sla_met else 'sla-breach' }}">
          {{ '● SLA MET' if sla_met else '● SLA BREACH' }} (&ge; {{ "%.1f"|format(sla_target_pct) }}%)
        </span>
        <button type="button" class="btn-print" onclick="window.print()">Print / Save PDF</button>
      </div>
    </header>

    <div class="kpis">
      <div class="kpi kpi-uptime">
        <div class="kpi-label">Uptime &amp; SLA</div>
        <div class="kpi-value">{{ "%.2f"|format(uptime_pct) }}%</div>
        <div class="kpi-sub">SLA Target: {{ "%.1f"|format(sla_target_pct) }}% &bull; Loss: {{ "%.2f"|format(avg_loss_pct) }}%</div>
      </div>
      <div class="kpi kpi-latency">
        <div class="kpi-label">Avg / P95 Latency</div>
        <div class="kpi-value">{{ avg_latency_str }} / {{ p95_latency_str }}</div>
        <div class="kpi-sub">P99: {{ p99_latency_str }} &bull; Public targets</div>
      </div>
      <div class="kpi kpi-jitter">
        <div class="kpi-label">Avg Jitter</div>
        <div class="kpi-value">{{ avg_jitter_str }}</div>
        <div class="kpi-sub">Mean consecutive delta</div>
      </div>
      <div class="kpi kpi-outages">
        <div class="kpi-label">Outages &amp; Downtime</div>
        <div class="kpi-value">{{ outage_count }} Outage{{ '' if outage_count == 1 else 's' }}</div>
        <div class="kpi-sub">ISP: {{ isp_outage_count }} &bull; Local: {{ local_outage_count }}{% if dns_outage_count %} &bull; DNS: {{ dns_outage_count }}{% endif %} &bull; {{ total_downtime_str }}</div>
      </div>
    </div>

    <div class="chart-box">
      <img src="{{ png_filename }}" alt="StillUp Stability Chart" />
    </div>

    <h2>Incident Log</h2>
    {% if incidents %}
    <div class="table-card">
      <table>
        <thead>
          <tr>
            <th>Start Time (UTC)</th>
            <th>End Time (UTC)</th>
            <th>Duration</th>
            <th>Type</th>
            <th>Peak Latency</th>
            <th>Avg Loss</th>
          </tr>
        </thead>
        <tbody>
          {% for inc in incidents %}
          <tr>
            <td class="mono">{{ inc.started_at }}</td>
            <td class="mono">{{ inc.ended_at }}</td>
            <td class="mono">{{ inc.duration }}</td>
            <td><span class="badge badge-{{ inc.incident_type }}">{{ inc.incident_type }}</span></td>
            <td class="mono">{{ inc.max_rtt }}</td>
            <td class="mono">{{ inc.avg_loss }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
    {% else %}
    <p class="subtitle">No incidents were recorded during this window.</p>
    {% endif %}

    <footer class="footer">
      <span>Generated by StillUp v{{ version }} by <a href="https://github.com/f0rlinux-git" target="_blank" rel="noopener noreferrer">f0rlinux</a></span>
      <span class="mono">Privacy-First Telemetry &bull; No Public IP or SSID Logged</span>
    </footer>
  </div>
</body>
</html>
"""


def generate_report(
    measurements: Sequence[Measurement],
    incidents: Sequence[Incident],
    start_utc: datetime,
    end_utc: datetime,
    output_dir: str | Path,
    high_latency_ms: float = 100.0,
    report_timestamp: datetime | None = None,
    sla_target_pct: float = 99.5,
) -> GeneratedReport:
    """Generate PNG dashboard, Markdown summary, and HTML outage report."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    gen_ts = report_timestamp or datetime.now(timezone.utc)
    stamp = gen_ts.strftime("%Y-%m-%d_%H%M")
    stem = f"report_{stamp}"
    png_path = out_dir / f"{stem}.png"
    md_path = out_dir / f"{stem}.md"
    html_path = out_dir / f"{stem}.html"

    summary = compute_summary(measurements, incidents, start_utc, end_utc)
    _render_dashboard_png(
        output_path=png_path,
        measurements=measurements,
        incidents=incidents,
        summary=summary,
        high_latency_ms=high_latency_ms,
        sla_target_pct=sla_target_pct,
        generated_at=gen_ts,
    )

    formatted_incidents = [
        {
            "started_at": parse_iso_utc(inc.started_at).strftime("%Y-%m-%d %H:%M:%S"),
            "ended_at": (
                parse_iso_utc(inc.ended_at).strftime("%Y-%m-%d %H:%M:%S")
                if inc.ended_at
                else "Ongoing"
            ),
            "duration": format_duration(inc.duration_sec),
            "incident_type": inc.incident_type,
            "max_rtt": f"{inc.max_rtt_ms:.1f} ms" if inc.max_rtt_ms is not None else "N/A",
            "avg_loss": f"{inc.avg_loss_pct:.1f}%",
        }
        for inc in incidents
    ]

    sla_met = summary.uptime_pct >= sla_target_pct
    context = {
        "start_utc": summary.start_utc.strftime("%Y-%m-%d %H:%M:%S"),
        "end_utc": summary.end_utc.strftime("%Y-%m-%d %H:%M:%S"),
        "total_cycles": summary.total_cycles,
        "uptime_pct": summary.uptime_pct,
        "sla_target_pct": sla_target_pct,
        "sla_met": sla_met,
        "avg_latency_str": f"{summary.avg_latency_ms:.1f} ms" if summary.avg_latency_ms is not None else "N/A",
        "p95_latency_str": f"{summary.p95_latency_ms:.1f} ms" if summary.p95_latency_ms is not None else "N/A",
        "p99_latency_str": f"{summary.p99_latency_ms:.1f} ms" if summary.p99_latency_ms is not None else "N/A",
        "avg_jitter_str": f"{summary.avg_jitter_ms:.2f} ms" if summary.avg_jitter_ms is not None else "N/A",
        "avg_loss_pct": summary.avg_loss_pct,
        "outage_count": summary.outage_count,
        "isp_outage_count": summary.isp_outage_count,
        "local_outage_count": summary.local_outage_count,
        "dns_outage_count": summary.dns_outage_count,
        "total_downtime_str": format_duration(summary.total_downtime_sec),
        "png_filename": png_path.name,
        "incidents": formatted_incidents,
        "logo_data_uri": _logo_data_uri(),
        "version": __version__,
    }

    env = Environment(loader=BaseLoader(), autoescape=False)
    md_path.write_text(env.from_string(_MARKDOWN_TEMPLATE).render(**context), encoding="utf-8")

    html_env = Environment(loader=BaseLoader(), autoescape=True)
    html_path.write_text(html_env.from_string(_HTML_TEMPLATE).render(**context), encoding="utf-8")

    return GeneratedReport(
        png_path=png_path,
        markdown_path=md_path,
        html_path=html_path,
        summary=summary,
    )
