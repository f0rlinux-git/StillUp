"""Unit tests for per-application active network connection monitoring."""

from __future__ import annotations

import socket
from types import SimpleNamespace

import psutil

from stillup import connections


def test_format_rate() -> None:
    assert connections.format_rate(None) == "—"
    assert connections.format_rate(512.0) == "512 B/s"
    assert connections.format_rate(2048.0) == "2.0 KB/s"
    assert connections.format_rate(5.5 * 1024 * 1024) == "5.5 MB/s"


def test_collect_active_apps_groups_filters_and_sorts(monkeypatch) -> None:
    fake_conns = [
        # Loopback should be filtered out by default
        SimpleNamespace(
            pid=100,
            type=socket.SOCK_STREAM,
            status="ESTABLISHED",
            raddr=SimpleNamespace(ip="127.0.0.1", port=8000),
        ),
        # Listening socket with no raddr should be filtered out by default
        SimpleNamespace(
            pid=100,
            type=socket.SOCK_STREAM,
            status="LISTEN",
            raddr=(),
        ),
        # Browser with 2 established connections
        SimpleNamespace(
            pid=200,
            type=socket.SOCK_STREAM,
            status="ESTABLISHED",
            raddr=SimpleNamespace(ip="1.1.1.1", port=443),
        ),
        SimpleNamespace(
            pid=200,
            type=socket.SOCK_STREAM,
            status="ESTABLISHED",
            raddr=SimpleNamespace(ip="8.8.8.8", port=443),
        ),
        # Background updater with 1 TIME_WAIT connection
        SimpleNamespace(
            pid=300,
            type=socket.SOCK_DGRAM,
            status="NONE",
            raddr=SimpleNamespace(ip="9.9.9.9", port=53),
        ),
        # Elevated process causing AccessDenied on name lookup
        SimpleNamespace(
            pid=4,
            type=socket.SOCK_STREAM,
            status="ESTABLISHED",
            raddr=SimpleNamespace(ip="13.107.42.14", port=443),
        ),
    ]

    class _FakeProcess:
        def __init__(self, pid: int) -> None:
            self.pid = pid

        def name(self) -> str:
            if self.pid == 4:
                raise psutil.AccessDenied(self.pid)
            if self.pid == 100:
                return "local_dev.exe"
            if self.pid == 200:
                return "chrome.exe"
            raise psutil.NoSuchProcess(self.pid)

    monkeypatch.setattr(psutil, "net_connections", lambda kind="inet": fake_conns)
    monkeypatch.setattr(psutil, "Process", _FakeProcess)

    apps, total_active, denied = connections.collect_active_apps(include_local=False, top=10)
    assert total_active == 4
    assert denied == 1
    assert len(apps) == 3

    # Sorted by established_count DESC: chrome.exe (2), System / Protected (1), Unknown (0)
    assert apps[0].name == "chrome.exe"
    assert apps[0].established_count == 2
    assert apps[0].protocols == ["TCP"]
    assert apps[0].remote_endpoints == ["1.1.1.1:443", "8.8.8.8:443"]

    assert apps[1].name == "System / Protected"
    assert apps[1].pid == 4
    assert apps[1].established_count == 1

    assert apps[2].name == "Unknown"
    assert apps[2].protocols == ["UDP"]

    # With include_local=True, loopback and listening sockets are included
    all_apps, all_total, _ = connections.collect_active_apps(include_local=True, top=10)
    assert all_total == 6
    assert any(a.name == "local_dev.exe" for a in all_apps)


def test_collect_active_apps_handles_global_access_denied(monkeypatch) -> None:
    def _raise_denied(kind: str = "inet"):
        raise psutil.AccessDenied()

    monkeypatch.setattr(psutil, "net_connections", _raise_denied)
    apps, total, denied = connections.collect_active_apps()
    assert apps == []
    assert total == 0
    assert denied == 1


def test_identify_port_service() -> None:
    assert connections.identify_port_service(443, "TCP") == "HTTPS"
    assert connections.identify_port_service(443, "UDP") == "QUIC"
    assert connections.identify_port_service(80, "TCP") == "HTTP"
    assert connections.identify_port_service(53, "UDP") == "DNS"
    assert connections.identify_port_service(22, "TCP") == "SSH"
    assert connections.identify_port_service(3389, "TCP") == "RDP"
    assert connections.identify_port_service(445, "TCP") == "SMB"
    assert connections.identify_port_service(21, "TCP") == "FTP"
    assert connections.identify_port_service(23, "TCP") == "Telnet"
    assert connections.identify_port_service(587, "TCP") == "SMTP"
    assert connections.identify_port_service(993, "TCP") == "IMAPS"
    assert connections.identify_port_service(123, "UDP") == "NTP"
    assert connections.identify_port_service(51820, "UDP") == "VPN"
    assert connections.identify_port_service(3478, "UDP") == "STUN"
    assert connections.identify_port_service(5432, "TCP") == "DB"
    assert connections.identify_port_service(5900, "TCP") == "VNC"
    assert connections.identify_port_service(6697, "TCP") == "IRC"
    assert connections.identify_port_service(9050, "TCP") == "Tor"
    assert connections.identify_port_service(4444, "TCP") == "Flagged"
    assert connections.identify_port_service(54321, "TCP") == ""
    assert connections.identify_port_service(None, "TCP") == ""


def test_classify_connection_zone() -> None:
    assert connections.classify_connection_zone("1.1.1.1", is_listening=True) == "listening"
    assert connections.classify_connection_zone("127.0.0.1") == "loopback"
    assert connections.classify_connection_zone("::1") == "loopback"
    assert connections.classify_connection_zone("0.0.0.0") == "loopback"
    assert connections.classify_connection_zone("192.168.1.10") == "lan"
    assert connections.classify_connection_zone("10.0.0.5") == "lan"
    assert connections.classify_connection_zone("172.16.0.1") == "lan"
    assert connections.classify_connection_zone("100.64.0.1") == "cgnat"
    assert connections.classify_connection_zone("1.1.1.1") == "wan"


def test_assess_connection_risk_heuristics() -> None:
    # temp_exec
    level, reasons = connections.assess_connection_risk(
        exe_path=r"C:\Users\alice\AppData\Local\Temp\evil.exe",
        process_name="evil.exe",
        protocol="TCP",
        status="ESTABLISHED",
        local_ip="192.168.1.5",
        local_port=51234,
        remote_ip="1.1.1.1",
        remote_port=443,
        zone="wan",
    )
    assert level == "high"
    assert "temp_exec" in reasons

    # suspicious_port (4444)
    level, reasons = connections.assess_connection_risk(
        exe_path="/usr/bin/python3",
        process_name="python3",
        protocol="TCP",
        status="ESTABLISHED",
        local_ip="10.0.0.2",
        local_port=40000,
        remote_ip="198.51.100.2",
        remote_port=4444,
        zone="wan",
    )
    assert level == "high"
    assert "suspicious_port" in reasons

    # cleartext_port (Telnet 23 -> warn, HTTP 80 -> info)
    level, reasons = connections.assess_connection_risk(
        exe_path="/usr/bin/telnet",
        process_name="telnet",
        protocol="TCP",
        status="ESTABLISHED",
        local_ip="10.0.0.2",
        local_port=40001,
        remote_ip="198.51.100.3",
        remote_port=23,
        zone="wan",
    )
    assert level == "warn"
    assert "cleartext_port" in reasons

    level_http, reasons_http = connections.assess_connection_risk(
        exe_path="/usr/bin/curl",
        process_name="curl",
        protocol="TCP",
        status="ESTABLISHED",
        local_ip="10.0.0.2",
        local_port=40002,
        remote_ip="93.184.216.34",
        remote_port=80,
        zone="wan",
    )
    assert level_http == "info"
    assert "cleartext_port" in reasons_http

    # exposed_listen
    level, reasons = connections.assess_connection_risk(
        exe_path="/usr/sbin/sshd",
        process_name="sshd",
        protocol="TCP",
        status="LISTEN",
        local_ip="0.0.0.0",
        local_port=22,
        remote_ip=None,
        remote_port=None,
        zone="listening",
    )
    assert level == "warn"
    assert "exposed_listen" in reasons

    # unknown_process
    level, reasons = connections.assess_connection_risk(
        exe_path=None,
        process_name="Unknown",
        protocol="TCP",
        status="ESTABLISHED",
        local_ip="10.0.0.2",
        local_port=50000,
        remote_ip="1.1.1.1",
        remote_port=443,
        zone="wan",
    )
    assert level == "warn"
    assert "unknown_process" in reasons


def test_capture_snapshot_tcp_udp_listening_fanout_and_events(monkeypatch) -> None:
    fake_conns = [
        SimpleNamespace(
            pid=101,
            type=socket.SOCK_STREAM,
            status="LISTEN",
            laddr=SimpleNamespace(ip="0.0.0.0", port=8080),
            raddr=(),
        ),
        SimpleNamespace(
            pid=101,
            type=socket.SOCK_DGRAM,
            status="NONE",
            laddr=SimpleNamespace(ip="192.168.1.5", port=5353),
            raddr=SimpleNamespace(ip="8.8.8.8", port=53),
        ),
    ]
    # Add 26 unique external IPs for pid=202 to trigger high_fanout
    for i in range(1, 27):
        fake_conns.append(
            SimpleNamespace(
                pid=202,
                type=socket.SOCK_STREAM,
                status="ESTABLISHED",
                laddr=SimpleNamespace(ip="192.168.1.5", port=40000 + i),
                raddr=SimpleNamespace(ip=f"203.0.113.{i}", port=443),
            )
        )

    class _FakeProcess:
        def __init__(self, pid: int) -> None:
            self.pid = pid

        def name(self) -> str:
            return "svc.exe" if self.pid == 101 else "scanner.exe"

        def exe(self) -> str:
            return "/usr/bin/svc" if self.pid == 101 else "/usr/bin/scanner"

        def username(self) -> str:
            return "alice"

        def io_counters(self):
            return SimpleNamespace(read_bytes=1024, write_bytes=2048)

    monkeypatch.setattr(psutil, "net_connections", lambda kind="inet": fake_conns)
    monkeypatch.setattr(psutil, "Process", _FakeProcess)
    monkeypatch.setattr(psutil, "net_io_counters", lambda: SimpleNamespace(bytes_recv=1000, bytes_sent=500))

    sampler = connections.BandwidthSampler()
    snap = connections.capture_snapshot(sampler, include_local=True, top=20, resolve_dns=False)

    assert snap.tcp_total == 27
    assert snap.udp_total == 1
    assert snap.listening_total == 1
    assert snap.external_ips_total == 27
    assert snap.flagged_apps_count == 2  # pid 101 exposed_listen, pid 202 high_fanout
    assert len(snap.connections) == 28

    scanner_app = next(a for a in snap.apps if a.pid == 202)
    assert scanner_app.external_ip_count == 26
    assert "high_fanout" in scanner_app.risk_reasons
    assert scanner_app.risk_level == "warn"
    assert len(scanner_app.remote_endpoints) == 8
    assert len(scanner_app.connections) == 26

    # Recent events should record 27 external connections (listening excluded), and not duplicate on 2nd capture
    events = sampler.get_recent_events(limit=100)
    assert len(events) == 27
    connections.capture_snapshot(sampler, include_local=True, top=20, resolve_dns=False)
    assert len(sampler.get_recent_events(limit=100)) == 27


def test_inspect_process_detail_and_not_found(monkeypatch) -> None:
    class _FakeProc:
        def __init__(self, pid: int) -> None:
            if pid == 99999:
                raise psutil.NoSuchProcess(pid)
            self.pid = pid

        def name(self) -> str:
            return "app.exe"

        def exe(self) -> str:
            return "/opt/app/app.exe"

        def cmdline(self):
            return ["/opt/app/app.exe", "--serve"]

        def username(self) -> str:
            return "bob"

        def cwd(self) -> str:
            return "/opt/app"

        def create_time(self) -> float:
            return 1700000000.0

        def cpu_percent(self, interval=None) -> float:
            return 3.5

        def memory_info(self):
            return SimpleNamespace(rss=50 * 1024 * 1024)

        def ppid(self) -> int:
            return 1

        def net_connections(self, kind="inet"):
            return [
                SimpleNamespace(
                    pid=self.pid,
                    type=socket.SOCK_STREAM,
                    status="ESTABLISHED",
                    laddr=SimpleNamespace(ip="10.0.0.2", port=55555),
                    raddr=SimpleNamespace(ip="1.1.1.1", port=443),
                )
            ]

    monkeypatch.setattr(psutil, "Process", _FakeProc)
    monkeypatch.setattr(psutil, "net_connections", lambda kind="inet": [])

    detail = connections.inspect_process_detail(4242)
    assert detail["pid"] == 4242
    assert detail["name"] == "app.exe"
    assert detail["memory_mb"] == 50.0
    assert detail["tcp_count"] == 1
    assert len(detail["connections"]) == 1
    assert detail["connections"][0]["service"] == "HTTPS"

    missing = connections.inspect_process_detail(99999)
    assert missing["name"] is None
    assert missing["connections"] == []


def test_serialize_apps_snapshot_and_cli_renderable(monkeypatch) -> None:
    from stillup.cli import _build_apps_renderable
    from stillup.monitor import serialize_apps_snapshot

    sock = connections.SocketConnectionDetail(
        pid=123,
        process_name="curl.exe",
        exe_path="/tmp/curl.exe",
        username="alice",
        protocol="TCP",
        status="ESTABLISHED",
        local_ip="192.168.1.5",
        local_port=50000,
        remote_ip="1.1.1.1",
        remote_port=443,
        remote_hostname="one.one.one.one",
        service="HTTPS",
        direction="outbound",
        zone="wan",
        risk_level="high",
        risk_reasons=["temp_exec"],
    )
    app_usage = connections.AppNetworkUsage(
        pid=123,
        name="curl.exe",
        established_count=1,
        total_connections=1,
        remote_endpoints=["1.1.1.1:443"],
        protocols=["TCP"],
        exe_path="/tmp/curl.exe",
        username="alice",
        tcp_count=1,
        external_ip_count=1,
        services=["HTTPS"],
        risk_level="high",
        risk_reasons=["temp_exec"],
        connections=[sock],
    )
    snap = connections.NetworkActivitySnapshot(
        timestamp_utc="2026-12-17T00:00:00+00:00",
        download_bps=1024.0,
        upload_bps=512.0,
        apps=[app_usage],
        total_active_connections=1,
        access_denied_count=0,
        tcp_total=1,
        udp_total=0,
        listening_total=0,
        external_ips_total=1,
        flagged_apps_count=1,
        connections=[sock],
    )
    payload = serialize_apps_snapshot(snap)
    assert payload["tcp_total"] == 1
    assert payload["flagged_apps_count"] == 1
    assert payload["apps"][0]["risk_level"] == "high"
    assert len(payload["connections"]) == 1

    assert _build_apps_renderable(snap, proto="tcp", flagged=True, sockets=False) is not None
    assert _build_apps_renderable(snap, proto="all", flagged=True, sockets=True) is not None
