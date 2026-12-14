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
