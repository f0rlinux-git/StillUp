"""Typer CLI entry point for StillUp."""

from __future__ import annotations

import asyncio
import csv
import re
import signal
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.table import Table

from stillup import __version__
from stillup.analyzer import ConnectionAnalyzer, CycleClassification
from stillup.collector import NetworkCollector
from stillup.config import StillUpConfig, load_config, parse_duration
from stillup.connections import BandwidthSampler, NetworkActivitySnapshot, capture_snapshot, format_rate
from stillup.demo import generate_demo_dataset
from stillup.reporter import format_duration, generate_report
from stillup.storage import Storage

app = typer.Typer(
    name="stillup",
    help="Lightweight background internet stability monitor and outage reporter.",
    no_args_is_help=True,
)
targets_app = typer.Typer(
    name="targets",
    help="Manage saved IP and hostname targets.",
    no_args_is_help=True,
)
app.add_typer(targets_app, name="targets")
console = Console()


def _resolve_cli_target(raw: str, config_path: Path = Path("config.yaml")) -> str:
    """Resolve a saved target label to its address if configured, otherwise return *raw*."""
    if not config_path.exists():
        return raw
    try:
        cfg = load_config(config_path)
        db_file = Path(cfg.db_path)
        if not db_file.exists():
            return raw
        with Storage(db_file) as storage:
            return storage.resolve_target_address(raw)
    except Exception:
        return raw


@targets_app.command("list")
def targets_list(
    category: Optional[str] = typer.Option(None, "--category", help="Filter saved targets by category."),
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
) -> None:
    """List saved IP and hostname targets."""
    cfg = load_config(config)
    with Storage(cfg.db_path) as storage:
        items = storage.list_saved_targets(category=category)

    if not items:
        console.print("[dim]No saved targets found.[/]")
        return

    table = Table(title="Saved Targets", expand=True, show_header=True, header_style="bold cyan")
    table.add_column("ID", justify="right", width=4)
    table.add_column("Address")
    table.add_column("Label")
    table.add_column("Category")
    table.add_column("Pinned", justify="center")
    table.add_column("Uses", justify="right")
    table.add_column("Notes", style="dim")

    for item in items:
        table.add_row(
            str(item.id if item.id is not None else "—"),
            item.address,
            item.label or "—",
            item.category,
            "[yellow]★[/]" if item.pinned else "—",
            str(item.use_count),
            item.notes or "—",
        )
    console.print(table)


@targets_app.command("add")
def targets_add(
    address: str = typer.Argument(..., help="Target IP address or hostname."),
    label: str = typer.Option("", "--label", "-l", help="Friendly label for the target."),
    category: str = typer.Option("general", "--category", help="Category (general, gaming, work, dns, isp)."),
    notes: str = typer.Option("", "--notes", help="Optional notes about this target."),
    pinned: bool = typer.Option(False, "--pinned/--no-pinned", help="Pin target to quick chips."),
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
) -> None:
    """Save or update a target IP or hostname."""
    from stillup.diagnostics import validate_target

    try:
        clean_addr = validate_target(address)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc

    cfg = load_config(config)
    with Storage(cfg.db_path) as storage:
        saved = storage.upsert_saved_target(
            clean_addr,
            label=label,
            category=category,
            notes=notes,
            pinned=pinned,
        )
    label_part = f" ({saved.label})" if saved.label else ""
    console.print(
        f"[green]Saved target #{saved.id}:[/] [bold]{saved.address}[/]{label_part} "
        f"[dim][{saved.category}][/]"
    )


@targets_app.command("remove")
def targets_remove(
    target_id: int = typer.Argument(..., help="ID of the saved target to remove."),
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
) -> None:
    """Remove a saved target by its ID."""
    cfg = load_config(config)
    with Storage(cfg.db_path) as storage:
        deleted = storage.delete_saved_target(target_id)
    if not deleted:
        console.print(f"[red]Saved target #{target_id} not found.[/]")
        raise typer.Exit(code=1)
    console.print(f"[green]Removed saved target #{target_id}.[/]")


def parse_window_spec(spec: str) -> timedelta:
    """Parse a human duration string like '24h', '7d', '30m', or '1h30m' into a timedelta."""
    try:
        return parse_duration(spec)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc


def _status_style(status: str) -> str:
    if status == "OK":
        return "bold green"
    if status in ("DEGRADED", "DEGRADED_BURST"):
        return "bold yellow"
    if status == "DNS_OUTAGE":
        return "bold magenta"
    if status in ("ISP_OUTAGE", "LOCAL_OUTAGE", "UNREACHABLE"):
        return "bold red"
    return "dim"


def _build_status_renderable(
    cfg: StillUpConfig,
    storage: Storage,
) -> Panel:
    """Build a Rich Panel showing the latest probe metrics and recent incidents."""
    latest = storage.get_latest_measurements()
    incidents = storage.get_incidents(limit=5)

    table = Table(expand=True, show_header=True, header_style="bold cyan")
    table.add_column("Layer", style="dim", width=9)
    table.add_column("Target")
    table.add_column("RTT (ms)", justify="right")
    table.add_column("Jitter (ms)", justify="right")
    table.add_column("Loss (%)", justify="right")
    table.add_column("Status", justify="center")
    table.add_column("Updated (UTC)", style="dim")

    if latest:
        for m in latest:
            rtt_str = f"{m.rtt_ms:.2f}" if m.rtt_ms is not None else "—"
            jit_str = f"{m.jitter_ms:.2f}" if m.jitter_ms is not None else "—"
            loss_str = f"{m.packet_loss_pct:.1f}%"
            ts_str = m.timestamp_utc[:19].replace("T", " ")
            table.add_row(
                m.target_type,
                m.target,
                rtt_str,
                jit_str,
                loss_str,
                f"[{_status_style(m.status)}]{m.status}[/]",
                ts_str,
            )
    else:
        table.add_row("—", "No measurements yet", "—", "—", "—", "[dim]WAITING[/]", "—")

    inc_table = Table(
        title="Recent Incidents",
        expand=True,
        show_header=True,
        header_style="bold magenta",
    )
    inc_table.add_column("Type")
    inc_table.add_column("Started (UTC)")
    inc_table.add_column("Duration", justify="right")
    inc_table.add_column("Peak RTT", justify="right")
    inc_table.add_column("Avg Loss", justify="right")
    inc_table.add_column("State", justify="center")

    if incidents:
        for inc in incidents:
            state = "[green]RESOLVED[/]" if inc.resolved else "[bold red]ACTIVE[/]"
            peak = f"{inc.max_rtt_ms:.1f} ms" if inc.max_rtt_ms is not None else "N/A"
            inc_table.add_row(
                f"[{_status_style(inc.incident_type)}]{inc.incident_type}[/]",
                inc.started_at[:19].replace("T", " "),
                format_duration(inc.duration_sec),
                peak,
                f"{inc.avg_loss_pct:.1f}%",
                state,
            )
    else:
        inc_table.add_row("[green]None[/]", "—", "—", "—", "—", "[green]HEALTHY[/]")

    from rich.console import Group

    return Panel(
        Group(table, inc_table),
        title=f"[bold cyan]StillUp v{__version__}[/]  •  DB: {cfg.db_path}",
        border_style="bright_black",
    )


@app.command()
def start(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
    interval: Optional[float] = typer.Option(
        None, "--interval", "-i", help="Override probe interval in seconds."
    ),
    tray: bool = typer.Option(False, "--tray", help="Show a system tray icon (requires pystray + Pillow)."),
    duration: Optional[float] = typer.Option(
        None, "--duration", help="Optional max runtime in seconds (useful for testing)."
    ),
) -> None:
    """Start the background connectivity monitor and periodic report scheduler."""
    cfg = load_config(config)
    probe_interval = interval if interval is not None else cfg.probe_interval_sec
    if probe_interval <= 0:
        raise typer.BadParameter("--interval must be greater than 0.")

    storage = Storage(cfg.db_path)
    collector = NetworkCollector(
        public_targets=cfg.public_targets,
        gateway=cfg.gateway,
        packets_per_probe=cfg.packets_per_probe,
        timeout_sec=cfg.timeout_sec,
        dns_targets=cfg.dns_targets,
        dns_query_domain=cfg.dns_query_domain,
    )
    analyzer = ConnectionAnalyzer(storage=storage, thresholds=cfg.thresholds)

    stop_event = asyncio.Event()
    loop_holder: dict[str, asyncio.AbstractEventLoop] = {}

    def request_stop() -> None:
        loop = loop_holder.get("loop")
        if loop and not loop.is_closed():
            loop.call_soon_threadsafe(stop_event.set)

    def _generate_periodic_report() -> None:
        now = datetime.now(timezone.utc)
        start_dt = now - timedelta(hours=cfg.scheduled_report_interval_hours)
        measurements = storage.get_measurements(start_utc=start_dt.isoformat(), end_utc=now.isoformat())
        incidents = storage.get_incidents(start_utc=start_dt.isoformat(), end_utc=now.isoformat())
        report = generate_report(
            measurements=measurements,
            incidents=incidents,
            start_utc=start_dt,
            end_utc=now,
            output_dir=cfg.reports_dir,
            high_latency_ms=cfg.thresholds.high_latency_ms,
            report_timestamp=now,
            sla_target_pct=cfg.sla_target_pct,
        )
        console.log(f"[green]Generated scheduled report:[/] {report.png_path}")

    tray_ctrl = None
    if tray:
        try:
            from stillup.tray import TrayController

            tray_ctrl = TrayController(
                reports_dir=Path(cfg.reports_dir),
                on_generate_report=_generate_periodic_report,
                on_quit=request_stop,
            )
            tray_ctrl.start()
        except RuntimeError as exc:
            console.print(f"[yellow]Tray disabled:[/] {exc}")

    async def _run_monitor() -> None:
        loop = asyncio.get_running_loop()
        loop_holder["loop"] = loop

        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                loop.add_signal_handler(sig, stop_event.set)
            except (NotImplementedError, RuntimeError):
                signal.signal(sig, lambda _s, _f: request_stop())

        started_monotonic = time.monotonic()
        report_interval_sec = cfg.scheduled_report_interval_hours * 3600.0
        next_report_at = started_monotonic + report_interval_sec
        notified_fallback = False

        console.print(
            f"[bold green]StillUp v{__version__} started[/] "
            f"(interval={probe_interval}s, targets={', '.join(cfg.public_targets)}, db={cfg.db_path})"
        )

        while not stop_event.is_set():
            cycle_start = time.monotonic()
            cycle = await collector.probe_cycle()
            outcome = analyzer.process_cycle(cycle)

            if collector.using_tcp_fallback and not notified_fallback:
                console.log(
                    "[yellow]Unprivileged ICMP blocked by OS; using async TCP latency fallback.[/]"
                )
                notified_fallback = True

            rtt_str = f"{outcome.public_avg_rtt_ms:.1f}ms" if outcome.public_avg_rtt_ms is not None else "N/A"
            jit_str = f"{outcome.public_avg_jitter_ms:.1f}ms" if outcome.public_avg_jitter_ms is not None else "N/A"
            gw_str = (
                f"{cycle.gateway_result.target} ({cycle.gateway_result.rtt_ms:.1f}ms)"
                if cycle.gateway_result and cycle.gateway_result.rtt_ms is not None
                else (cycle.gateway_result.target if cycle.gateway_result else "none")
            )
            status_val = outcome.classification.value
            console.log(
                f"[{_status_style(status_val)}]{status_val:<12}[/] "
                f"public_rtt={rtt_str} jitter={jit_str} loss={outcome.public_avg_loss_pct:.1f}% "
                f"gw={gw_str}"
            )

            if tray_ctrl is not None:
                tray_ctrl.update_status(
                    status_val,
                    f"StillUp: {status_val} | RTT {rtt_str} | Loss {outcome.public_avg_loss_pct:.0f}%",
                )

            now_mono = time.monotonic()
            if now_mono >= next_report_at:
                _generate_periodic_report()
                storage.prune_old_data(cfg.retention_days)
                next_report_at = now_mono + report_interval_sec

            if duration is not None and (now_mono - started_monotonic) >= duration:
                break

            sleep_for = max(0.1, probe_interval - (time.monotonic() - cycle_start))
            if duration is not None:
                remaining = duration - (time.monotonic() - started_monotonic)
                if remaining <= 0:
                    break
                sleep_for = min(sleep_for, remaining)

            try:
                await asyncio.wait_for(stop_event.wait(), timeout=sleep_for)
            except asyncio.TimeoutError:
                pass

    try:
        asyncio.run(_run_monitor())
    except KeyboardInterrupt:
        pass
    finally:
        if tray_ctrl is not None:
            tray_ctrl.stop()
        storage.close()
        console.print("[dim]StillUp stopped cleanly.[/]")


@app.command()
def status(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
    refresh: float = typer.Option(2.0, "--refresh", "-r", help="Live refresh interval in seconds."),
    once: bool = typer.Option(False, "--once", help="Print status snapshot once and exit."),
) -> None:
    """Display a live terminal dashboard of target latency, jitter, loss, and incidents."""
    cfg = load_config(config)
    storage = Storage(cfg.db_path)

    try:
        if not storage.get_latest_measurements():
            # Perform one immediate probe so `stillup status` is useful even before `start`.
            collector = NetworkCollector(
                public_targets=cfg.public_targets,
                gateway=cfg.gateway,
                packets_per_probe=cfg.packets_per_probe,
                timeout_sec=cfg.timeout_sec,
                dns_targets=cfg.dns_targets,
                dns_query_domain=cfg.dns_query_domain,
            )
            analyzer = ConnectionAnalyzer(storage=storage, thresholds=cfg.thresholds)
            cycle = asyncio.run(collector.probe_cycle())
            analyzer.process_cycle(cycle)

        if once:
            console.print(_build_status_renderable(cfg, storage))
            return

        with Live(_build_status_renderable(cfg, storage), console=console, refresh_per_second=1) as live:
            while True:
                time.sleep(max(0.5, refresh))
                live.update(_build_status_renderable(cfg, storage))
    except KeyboardInterrupt:
        pass
    finally:
        storage.close()


@app.command()
def report(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
    last: str = typer.Option("24h", "--last", "-l", help="Time window (e.g. 1h, 24h, 7d)."),
    demo: bool = typer.Option(
        False, "--demo", help="Generate a 24-hour synthetic demo report without waiting."
    ),
    output_dir: Optional[Path] = typer.Option(
        None, "--output-dir", "-o", help="Override output directory for generated reports."
    ),
) -> None:
    """Generate a dark-themed PNG dashboard and Markdown/HTML outage reports."""
    cfg = load_config(config)
    target_dir = output_dir or Path(cfg.reports_dir)

    if demo:
        measurements, incidents, start_dt, end_dt = generate_demo_dataset()
    else:
        delta = parse_window_spec(last)
        end_dt = datetime.now(timezone.utc)
        start_dt = end_dt - delta
        storage = Storage(cfg.db_path)
        try:
            measurements = storage.get_measurements(
                start_utc=start_dt.isoformat(),
                end_utc=end_dt.isoformat(),
            )
            incidents = storage.get_incidents(
                start_utc=start_dt.isoformat(),
                end_utc=end_dt.isoformat(),
            )
        finally:
            storage.close()

    generated = generate_report(
        measurements=measurements,
        incidents=incidents,
        start_utc=start_dt,
        end_utc=end_dt,
        output_dir=target_dir,
        high_latency_ms=cfg.thresholds.high_latency_ms,
        sla_target_pct=cfg.sla_target_pct,
    )

    s = generated.summary
    console.print(f"[bold green]Report generated[/] (uptime={s.uptime_pct:.2f}%, outages={s.outage_count})")
    console.print(f"  PNG Dashboard : {generated.png_path}")
    console.print(f"  Markdown Log  : {generated.markdown_path}")
    console.print(f"  HTML Report   : {generated.html_path}")


@app.command()
def export(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
    fmt: str = typer.Option("csv", "--format", "-f", help="Export format (csv)."),
    last: str = typer.Option("24h", "--last", "-l", help="Time window (e.g. 1h, 24h, 7d)."),
    data_type: str = typer.Option(
        "measurements", "--type", "-t", help="Dataset to export: measurements or incidents."
    ),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Destination file path."),
) -> None:
    """Export measurements or incidents from SQLite to CSV."""
    if fmt.lower() != "csv":
        raise typer.BadParameter("Only 'csv' export format is currently supported.")
    kind = data_type.strip().lower()
    if kind not in ("measurements", "incidents"):
        raise typer.BadParameter("--type must be 'measurements' or 'incidents'.")

    cfg = load_config(config)
    delta = parse_window_spec(last)
    end_dt = datetime.now(timezone.utc)
    start_dt = end_dt - delta

    stamp = end_dt.strftime("%Y-%m-%d_%H%M")
    out_path = output or (Path(cfg.reports_dir) / f"stillup_{kind}_{stamp}.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    storage = Storage(cfg.db_path)
    try:
        if kind == "measurements":
            rows = storage.get_measurements(start_utc=start_dt.isoformat(), end_utc=end_dt.isoformat())
            with out_path.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh)
                writer.writerow(
                    ["id", "timestamp_utc", "target", "target_type", "rtt_ms", "jitter_ms", "packet_loss_pct", "status"]
                )
                for m in rows:
                    writer.writerow(
                        [m.id, m.timestamp_utc, m.target, m.target_type, m.rtt_ms, m.jitter_ms, m.packet_loss_pct, m.status]
                    )
            count = len(rows)
        else:
            rows = storage.get_incidents(start_utc=start_dt.isoformat(), end_utc=end_dt.isoformat())
            with out_path.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh)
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
            count = len(rows)
    finally:
        storage.close()

    console.print(f"[bold green]Exported {count} {kind} rows[/] -> {out_path}")


def _risk_badge(risk_level: str) -> str:
    if risk_level == "high":
        return "[bold red]HIGH[/]"
    if risk_level == "warn":
        return "[bold yellow]WARN[/]"
    if risk_level == "info":
        return "[cyan]INFO[/]"
    return "[dim]OK[/]"


def _build_apps_renderable(
    snapshot: NetworkActivitySnapshot,
    proto: str = "all",
    flagged: bool = False,
    sockets: bool = False,
) -> Panel:
    """Build a Rich Panel listing active per-process network connections or flat sockets."""
    from rich.console import Group
    from rich.text import Text

    proto_norm = proto.strip().upper()

    header = Text()
    header.append("Download: ", style="dim")
    header.append(format_rate(snapshot.download_bps), style="bold cyan")
    header.append("   Upload: ", style="dim")
    header.append(format_rate(snapshot.upload_bps), style="bold green")
    header.append("   Sockets: ", style="dim")
    header.append(str(snapshot.total_active_connections), style="bold white")
    header.append(f" (TCP {snapshot.tcp_total} / UDP {snapshot.udp_total} / Listen {snapshot.listening_total})", style="dim")
    if snapshot.flagged_apps_count > 0:
        header.append(f"   Flagged: {snapshot.flagged_apps_count}", style="bold yellow")

    if sockets:
        table = Table(expand=True, show_header=True, header_style="bold cyan")
        table.add_column("Process", min_width=16)
        table.add_column("PID", justify="right", width=7, style="dim")
        table.add_column("Proto", justify="center", width=6)
        table.add_column("Status", width=12)
        table.add_column("Local", min_width=15)
        table.add_column("Remote", min_width=18)
        table.add_column("Service", width=9)
        table.add_column("Zone", width=9)
        table.add_column("Risk", justify="center", width=6)

        filtered_conns = [
            c
            for c in snapshot.connections
            if (proto_norm == "ALL" or c.protocol == proto_norm)
            and (not flagged or c.risk_level in ("warn", "high"))
        ]
        if filtered_conns:
            for c in filtered_conns:
                pid_str = str(c.pid) if c.pid is not None else "—"
                local_str = f"{c.local_ip or '*'}:{c.local_port}" if c.local_port else (c.local_ip or "—")
                if c.remote_ip:
                    host_or_ip = c.remote_hostname or c.remote_ip
                    remote_str = f"{host_or_ip}:{c.remote_port}" if c.remote_port else host_or_ip
                else:
                    remote_str = "—"
                table.add_row(
                    c.process_name,
                    pid_str,
                    c.protocol,
                    c.status,
                    local_str,
                    remote_str,
                    c.service or "—",
                    c.zone,
                    _risk_badge(c.risk_level),
                )
        else:
            table.add_row("[dim]No matching sockets detected[/]", "—", "—", "—", "—", "—", "—", "—", "—")
    else:
        table = Table(expand=True, show_header=True, header_style="bold cyan")
        table.add_column("Application / Service", min_width=20)
        table.add_column("PID", justify="right", width=7, style="dim")
        table.add_column("Proto", justify="center", width=9)
        table.add_column("Established", justify="right", width=11)
        table.add_column("Total", justify="right", width=7)
        table.add_column("Risk", justify="center", width=6)
        table.add_column("Services", width=14)
        table.add_column("Remote Endpoints (Sample)")

        filtered_apps = [
            a
            for a in snapshot.apps
            if (proto_norm == "ALL" or proto_norm in a.protocols)
            and (not flagged or a.risk_level in ("warn", "high"))
        ]
        if filtered_apps:
            for app_row in filtered_apps:
                pid_str = str(app_row.pid) if app_row.pid is not None else "—"
                proto_str = "/".join(app_row.protocols) if app_row.protocols else "—"
                ep_str = ", ".join(app_row.remote_endpoints) if app_row.remote_endpoints else "—"
                svc_str = ", ".join(app_row.services[:3]) if app_row.services else "—"
                est_style = "bold green" if app_row.established_count > 0 else "dim"
                table.add_row(
                    app_row.name,
                    pid_str,
                    proto_str,
                    f"[{est_style}]{app_row.established_count}[/]",
                    str(app_row.total_connections),
                    _risk_badge(app_row.risk_level),
                    svc_str,
                    ep_str,
                )
        else:
            table.add_row("[dim]No matching active connections detected[/]", "—", "—", "0", "0", "—", "—", "—")

    items: list[object] = [header, table]
    if snapshot.access_denied_count > 0:
        items.append(
            Text(
                f"Note: {snapshot.access_denied_count} system/elevated socket(s) hidden or masked; run as Administrator for full process names.",
                style="dim yellow",
            )
        )

    return Panel(
        Group(*items),
        title=f"[bold cyan]StillUp v{__version__}[/]  •  Live Active Applications & Services",
        border_style="bright_black",
    )


@app.command()
def apps(
    refresh: float = typer.Option(2.0, "--refresh", "-r", help="Live refresh interval in seconds."),
    once: bool = typer.Option(False, "--once", help="Print active network apps once and exit."),
    top: int = typer.Option(20, "--top", "-n", help="Maximum number of processes to display."),
    show_all: bool = typer.Option(
        False, "--all", help="Include loopback and listening sockets without remote endpoints."
    ),
    proto: str = typer.Option("all", "--proto", help="Filter by protocol: all, tcp, or udp."),
    flagged: bool = typer.Option(False, "--flagged", help="Show only flagged/suspicious apps or sockets."),
    sockets: bool = typer.Option(False, "--sockets", help="Display flat TCP/UDP socket table instead of grouped apps."),
) -> None:
    """Display live applications and services actively using the network."""
    proto_norm = proto.strip().lower()
    if proto_norm not in ("all", "tcp", "udp"):
        raise typer.BadParameter("Invalid --proto value. Choose from: all, tcp, udp.")

    sampler = BandwidthSampler()
    sampler.sample_rates()

    if once:
        time.sleep(0.5)
        snapshot = capture_snapshot(sampler, include_local=show_all, top=top)
        console.print(_build_apps_renderable(snapshot, proto=proto_norm, flagged=flagged, sockets=sockets))
        return

    try:
        time.sleep(0.4)
        initial = capture_snapshot(sampler, include_local=show_all, top=top)
        with Live(
            _build_apps_renderable(initial, proto=proto_norm, flagged=flagged, sockets=sockets),
            console=console,
            refresh_per_second=1,
        ) as live:
            while True:
                time.sleep(max(0.5, refresh))
                snap = capture_snapshot(sampler, include_local=show_all, top=top)
                live.update(_build_apps_renderable(snap, proto=proto_norm, flagged=flagged, sockets=sockets))
    except KeyboardInterrupt:
        pass


@app.command()
def ping(
    target: str = typer.Argument(..., help="Target IP address, hostname, or saved label to ping."),
    count: int = typer.Option(4, "--count", "-n", help="Number of echo probes to send (1-50)."),
    timeout: float = typer.Option(2.0, "--timeout", "-t", help="Per-probe timeout in seconds."),
    interval: float = typer.Option(0.5, "--interval", "-i", help="Delay between probes in seconds."),
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
) -> None:
    """Ping a target IP or hostname live and display RTT, loss, and jitter."""
    from stillup.diagnostics import stream_ping, summarize_ping, validate_target

    resolved = _resolve_cli_target(target, config)
    try:
        clean_target = validate_target(resolved)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc

    samples = []

    async def _run_ping() -> None:
        console.print(f"[bold cyan]StillUp Ping[/] -> [bold]{clean_target}[/] (count={count}, timeout={timeout}s)")
        async for sample in stream_ping(clean_target, count=count, timeout_sec=timeout, interval_sec=interval):
            samples.append(sample)
            if sample.reachable and sample.rtt_ms is not None:
                console.print(
                    f"  seq={sample.seq:<2} target={sample.target} method={sample.method.upper():<4} "
                    f"rtt=[bold green]{sample.rtt_ms:.2f} ms[/] [green]OK[/]"
                )
            else:
                console.print(
                    f"  seq={sample.seq:<2} target={sample.target} method={sample.method.upper():<4} "
                    f"[bold red]TIMEOUT[/]"
                )

    try:
        asyncio.run(_run_ping())
    except KeyboardInterrupt:
        pass

    if samples:
        summary = summarize_ping(clean_target, samples)
        avg_str = f"{summary.avg_ms:.2f} ms" if summary.avg_ms is not None else "N/A"
        min_str = f"{summary.min_ms:.2f} ms" if summary.min_ms is not None else "N/A"
        max_str = f"{summary.max_ms:.2f} ms" if summary.max_ms is not None else "N/A"
        jit_str = f"{summary.jitter_ms:.2f} ms" if summary.jitter_ms is not None else "N/A"
        console.print(
            Panel(
                f"Sent: {summary.sent}  Received: {summary.received}  Loss: {summary.loss_pct:.1f}%\n"
                f"Min: {min_str}  Avg: {avg_str}  Max: {max_str}  Jitter: {jit_str}",
                title=f"[bold cyan]Ping Summary ({clean_target})[/]",
                border_style="bright_black",
            )
        )


@app.command()
def traceroute(
    target: str = typer.Argument(..., help="Target IP address, hostname, or saved label to trace."),
    max_hops: int = typer.Option(0, "--max-hops", "-m", help="Maximum number of hops (0 = unlimited up to 255)."),
    timeout: float = typer.Option(2.0, "--timeout", "-t", help="Per-hop timeout in seconds."),
    resolve: bool = typer.Option(False, "--resolve/--no-resolve", help="Resolve hop hostnames via DNS."),
    stop_after_timeouts: int = typer.Option(
        5, "--stop-after-timeouts", help="Stop after N consecutive timed-out hops (0 to disable)."
    ),
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
) -> None:
    """Run a live traceroute to a target IP or hostname."""
    import threading
    from stillup.diagnostics import iter_traceroute, validate_target

    resolved = _resolve_cli_target(target, config)
    try:
        clean_target = validate_target(resolved)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc

    cancel_ev = threading.Event()
    hops_label = "unlimited" if max_hops == 0 else str(max_hops)
    console.print(
        f"[bold cyan]StillUp Traceroute[/] -> [bold]{clean_target}[/] "
        f"(max_hops={hops_label}, timeout={timeout}s, resolve={'on' if resolve else 'off'})"
    )
    try:
        for hop in iter_traceroute(
            clean_target,
            max_hops=max_hops,
            timeout_sec=timeout,
            resolve_dns=resolve,
            stop_after_timeouts=stop_after_timeouts,
            cancel_event=cancel_ev,
        ):
            rtts = "  ".join(f"{r:.1f}ms" if r is not None else "*" for r in hop.rtts_ms)
            ip_display = hop.ip or "*"
            if hop.timed_out:
                console.print(f"  {hop.hop:>2}  [dim]{ip_display:<18}[/]  [yellow]Request timed out[/]")
            else:
                avg_str = f"avg={hop.avg_rtt_ms:.1f}ms" if hop.avg_rtt_ms is not None else ""
                console.print(f"  {hop.hop:>2}  [bold]{ip_display:<18}[/]  {rtts}  [cyan]{avg_str}[/]")
    except KeyboardInterrupt:
        cancel_ev.set()
        console.print("[dim]Traceroute cancelled.[/]")


@app.command()
def mtr(
    target: str = typer.Argument(..., help="Target IP address, hostname, or saved label to trace with MTR."),
    cycles: int = typer.Option(5, "--cycles", "-n", help="Number of probe cycles per hop (0 = continuous)."),
    max_hops: int = typer.Option(0, "--max-hops", "-m", help="Maximum number of hops (0 = unlimited up to 255)."),
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
) -> None:
    """Run an MTR-style multi-cycle hop latency and packet loss trace."""
    import threading
    from stillup.diagnostics import iter_mtr, validate_target

    resolved = _resolve_cli_target(target, config)
    try:
        clean_target = validate_target(resolved)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc

    cancel_ev = threading.Event()
    cycles_label = "continuous" if cycles == 0 else str(cycles)
    hops_label = "unlimited" if max_hops == 0 else str(max_hops)
    console.print(
        f"[bold cyan]StillUp MTR[/] -> [bold]{clean_target}[/] (cycles={cycles_label}, max_hops={hops_label})"
    )
    last_data: dict[str, object] | None = None
    try:
        for update in iter_mtr(clean_target, cycles=cycles, max_hops=max_hops, cancel_event=cancel_ev):
            last_data = update
            total_c = update.get("total_cycles")
            cycle_str = f"{update['cycle']}/{total_c}" if total_c else f"{update['cycle']}"
            console.print(f"  [dim]Cycle {cycle_str} completed ({len(update['hops'])} hops)[/]")
    except KeyboardInterrupt:
        cancel_ev.set()
        console.print("[dim]MTR cancelled.[/]")

    if last_data and last_data.get("hops"):
        table = Table(title=f"MTR Summary ({clean_target})", expand=True, show_header=True, header_style="bold cyan")
        table.add_column("Hop", justify="right", width=4)
        table.add_column("IP")
        table.add_column("Loss %", justify="right")
        table.add_column("Sent", justify="right")
        table.add_column("Last", justify="right")
        table.add_column("Avg", justify="right")
        table.add_column("Best", justify="right")
        table.add_column("Worst", justify="right")
        for h in last_data["hops"]:  # type: ignore[attr-defined]
            fmt = lambda v: f"{v:.2f} ms" if v is not None else "—"
            table.add_row(
                str(h["hop"]),
                str(h["ip"] or "*"),
                f"{h['loss_pct']:.1f}%",
                str(h["sent"]),
                fmt(h["last_ms"]),
                fmt(h["avg_ms"]),
                fmt(h["best_ms"]),
                fmt(h["worst_ms"]),
            )
        console.print(table)


@app.command()
def bufferbloat(
    target: str = typer.Option("1.1.1.1", "--target", "-t", help="Target IP or hostname for latency probing."),
    duration: float = typer.Option(10.0, "--duration", "-d", help="Duration in seconds per load phase (3-25)."),
) -> None:
    """Measure idle vs full-saturation Download + Upload latency (bufferbloat)."""
    import threading
    from stillup.diagnostics import run_bufferbloat_test, validate_target

    try:
        clean_target = validate_target(target)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc

    clamped_dur = max(3.0, min(25.0, float(duration)))
    idle_sec = 5.0 if clamped_dur >= 5.0 else max(1.0, round(clamped_dur * 0.5, 2))
    cancel_ev = threading.Event()
    console.print(f"[bold cyan]StillUp Bufferbloat Test[/] -> [bold]{clean_target}[/] (duration={clamped_dur:.0f}s/phase)")
    result: dict[str, object] | None = None
    try:
        for item in run_bufferbloat_test(
            target=clean_target,
            cancel_event=cancel_ev,
            duration_sec=clamped_dur,
            idle_sec=idle_sec,
        ):
            if item.get("event") == "phase":
                srv = item.get("server")
                srv_note = f" [{srv}]" if srv else ""
                console.print(f"  [dim]Phase: {item.get('phase')}{srv_note} ({item.get('progress')}%)[/]")
            elif item.get("event") == "done":
                result = item
    except KeyboardInterrupt:
        cancel_ev.set()
        console.print("[dim]Bufferbloat test cancelled.[/]")
        return

    if result:
        idle_s = f"{result['idle_rtt_ms']:.2f} ms" if result.get("idle_rtt_ms") is not None else "N/A"
        idle_med = f"{result['idle_median_ms']:.2f}" if result.get("idle_median_ms") is not None else "N/A"
        idle_p95 = f"{result['idle_p95_ms']:.2f}" if result.get("idle_p95_ms") is not None else "N/A"
        dl_s = f"{result['download_mbps']:.2f} Mbps" if result.get("download_mbps") is not None else "N/A"
        dl_rtt = f"{result['dl_loaded_rtt_ms']:.2f} ms" if result.get("dl_loaded_rtt_ms") is not None else "N/A"
        dl_med = f"{result['dl_median_ms']:.2f}" if result.get("dl_median_ms") is not None else "N/A"
        dl_p95 = f"{result['dl_p95_ms']:.2f}" if result.get("dl_p95_ms") is not None else "N/A"
        dl_delta = f"+{result['dl_delta_ms']:.2f} ms" if result.get("dl_delta_ms") is not None else "N/A"
        dl_srv = result.get("dl_server") or "N/A"
        ul_s = f"{result['upload_mbps']:.2f} Mbps" if result.get("upload_mbps") is not None else "N/A"
        ul_rtt = f"{result['ul_loaded_rtt_ms']:.2f} ms" if result.get("ul_loaded_rtt_ms") is not None else "N/A"
        ul_med = f"{result['ul_median_ms']:.2f}" if result.get("ul_median_ms") is not None else "N/A"
        ul_p95 = f"{result['ul_p95_ms']:.2f}" if result.get("ul_p95_ms") is not None else "N/A"
        ul_delta = f"+{result['ul_delta_ms']:.2f} ms" if result.get("ul_delta_ms") is not None else "N/A"
        ul_srv = result.get("ul_server") or "N/A"
        caps = result.get("capabilities") or {}
        cap_line = (
            f"Capabilities: Web={caps.get('web_browsing', 'N/A')}  |  "
            f"Calls={caps.get('video_calls', 'N/A')}  |  "
            f"Streaming={caps.get('video_streaming', 'N/A')}  |  "
            f"Gaming={caps.get('low_latency_gaming', 'N/A')}"
        )
        note = f"\n[yellow]{result['offline_note']}[/]" if result.get("offline_note") else ""
        console.print(
            Panel(
                f"Overall Grade: [bold]{result.get('grade', 'N/A')}[/]  (Direction: {result.get('bloat_direction', 'none')})  |  "
                f"Idle RTT: {idle_s} (Med: {idle_med} ms, P95: {idle_p95} ms)\n"
                f"Download: [cyan]{dl_s}[/]  [{dl_srv}]  (Loaded: {dl_rtt}, Med/P95: {dl_med}/{dl_p95} ms, Delta: {dl_delta}, Grade: {result.get('dl_grade', 'N/A')})\n"
                f"Upload:   [green]{ul_s}[/]  [{ul_srv}]  (Loaded: {ul_rtt}, Med/P95: {ul_med}/{ul_p95} ms, Delta: {ul_delta}, Grade: {result.get('ul_grade', 'N/A')})\n"
                f"{cap_line}{note}",
                title=f"[bold cyan]Bufferbloat Result ({clean_target})[/]",
                border_style="bright_black",
            )
        )


@app.command()
def ui(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Path to config.yaml."),
    host: str = typer.Option("127.0.0.1", "--host", help="Bind host for the local UI server."),
    port: int = typer.Option(8765, "--port", "-p", help="Port for the local UI server."),
    interval: Optional[float] = typer.Option(
        None, "--interval", "-i", help="Override probe interval in seconds."
    ),
    autostart: bool = typer.Option(
        True, "--autostart/--no-autostart", help="Start background probing immediately on launch."
    ),
    open_window: bool = typer.Option(
        True, "--open-window/--no-open-window", help="Open StillUp in a standalone desktop window."
    ),
    tray: bool = typer.Option(False, "--tray", help="Show a system tray icon (requires pystray + Pillow)."),
) -> None:
    """Launch the unified single-window live UI, log stream, and control console."""
    import threading
    from stillup.monitor import MonitorService
    from stillup.web_server import create_server, open_ui_window

    cfg = load_config(config)
    if interval is not None:
        if interval <= 0:
            raise typer.BadParameter("--interval must be greater than 0.")
        cfg.probe_interval_sec = interval

    service = MonitorService(config=cfg, config_path=config)
    server, url = create_server(service=service, host=host, port=port)

    tray_ctrl = None
    stop_requested = threading.Event()

    def _request_shutdown() -> None:
        stop_requested.set()

    if tray:
        try:
            from stillup.tray import TrayController

            tray_ctrl = TrayController(
                reports_dir=Path(cfg.reports_dir),
                on_generate_report=lambda: service.generate_report_now(window="24h", demo=False),
                on_quit=_request_shutdown,
                on_open_dashboard=lambda: open_ui_window(url),
            )
            service.tray_ctrl = tray_ctrl
            tray_ctrl.start()
        except RuntimeError as exc:
            console.print(f"[yellow]Tray disabled:[/] {exc}")

    server_thread = threading.Thread(target=server.serve_forever, name="stillup-http", daemon=True)
    server_thread.start()

    if autostart:
        service.start()

    console.print(
        f"[bold green]StillUp v{__version__} UI ready[/] -> [link={url}]{url}[/link] "
        f"(autostart={'on' if autostart else 'off'})"
    )
    if open_window:
        open_ui_window(url)

    def _sig_handler(_sig: int, _frame: object) -> None:
        stop_requested.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _sig_handler)
        except (ValueError, RuntimeError):
            pass

    try:
        while not stop_requested.is_set():
            stop_requested.wait(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        if tray_ctrl is not None:
            tray_ctrl.stop()
        service.shutdown()
        console.print("[dim]StillUp UI stopped cleanly.[/]")


if __name__ == "__main__":
    app()
