"""Unit tests for saved targets, target history, and CLI targets/resolution."""

from __future__ import annotations

from pathlib import Path
import re
import time
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from stillup.cli import _resolve_cli_target, app
from stillup.storage import SavedTarget, Storage


def test_saved_targets_upsert_get_list_and_stats(tmp_path: Path) -> None:
    db_file = tmp_path / "targets.db"
    with Storage(db_file) as storage:
        stats = storage.get_db_stats()
        assert stats["saved_targets_count"] == 0
        for key in (
            "db_path",
            "size_bytes",
            "measurements_count",
            "incidents_count",
            "snapshots_count",
            "journal_mode",
        ):
            assert key in stats

        t1 = storage.upsert_saved_target(
            "  1.1.1.1 ",
            label="Cloudflare DNS",
            category="dns",
            notes="Primary",
            pinned=True,
        )
        assert isinstance(t1, SavedTarget)
        assert t1.id is not None
        assert t1.address == "1.1.1.1"
        assert t1.label == "Cloudflare DNS"
        assert t1.category == "dns"
        assert t1.notes == "Primary"
        assert t1.pinned is True
        assert t1.use_count == 0
        assert t1.last_used_at is None
        assert t1.created_at != ""

        t2 = storage.upsert_saved_target(
            "8.8.8.8",
            label="Google DNS",
            category="dns",
            pinned=False,
        )
        t3 = storage.upsert_saved_target(
            "Example.COM",
            label="Example",
            category="work",
            pinned=False,
        )
        assert t3.address == "example.com"

        # Conflict update preserves id and created_at
        t1_updated = storage.upsert_saved_target(
            "1.1.1.1",
            label="CF DNS",
            category="dns",
            notes="Updated",
            pinned=True,
        )
        assert t1_updated.id == t1.id
        assert t1_updated.created_at == t1.created_at
        assert t1_updated.label == "CF DNS"
        assert t1_updated.notes == "Updated"

        assert storage.get_saved_target(t1.id) == t1_updated
        assert storage.get_saved_target(99999) is None
        assert storage.get_saved_target_by_address("  1.1.1.1 ") == t1_updated
        assert storage.get_saved_target_by_address("missing.invalid") is None

        all_targets = storage.list_saved_targets()
        assert [t.address for t in all_targets] == ["1.1.1.1", "8.8.8.8", "example.com"]

        work_targets = storage.list_saved_targets(category="work")
        assert [t.address for t in work_targets] == ["example.com"]

        assert storage.get_db_stats()["saved_targets_count"] == 3

        with pytest.raises(ValueError):
            storage.upsert_saved_target("   ")


def test_saved_targets_update_delete_and_resolve(tmp_path: Path) -> None:
    db_file = tmp_path / "targets_crud.db"
    with Storage(db_file) as storage:
        saved = storage.upsert_saved_target("104.16.132.229", label="Game Server", category="gaming")
        assert saved.id is not None

        assert storage.resolve_target_address("game server") == "104.16.132.229"
        assert storage.resolve_target_address("GAME SERVER") == "104.16.132.229"
        assert storage.resolve_target_address("8.8.4.4") == "8.8.4.4"

        updated = storage.update_saved_target(
            saved.id,
            label="Valorant EU",
            pinned=True,
            notes="Low ping",
        )
        assert updated is not None
        assert updated.label == "Valorant EU"
        assert updated.pinned is True
        assert updated.notes == "Low ping"
        assert updated.category == "gaming"

        assert storage.update_saved_target(99999, label="Nope") is None

        with pytest.raises(ValueError):
            storage.update_saved_target(saved.id, address="  ")

        assert storage.delete_saved_target(saved.id) is True
        assert storage.delete_saved_target(saved.id) is False
        assert storage.get_saved_target(saved.id) is None


def test_target_usage_and_recent_targets(tmp_path: Path) -> None:
    db_file = tmp_path / "targets_usage.db"
    with Storage(db_file) as storage:
        saved = storage.upsert_saved_target("1.1.1.1", label="Cloudflare", category="dns", pinned=True)
        assert saved.id is not None

        storage.record_target_usage("1.1.1.1")
        storage.record_target_usage("1.1.1.1")
        time.sleep(0.02)
        storage.record_target_usage("9.9.9.9")

        refreshed = storage.get_saved_target(saved.id)
        assert refreshed is not None
        assert refreshed.use_count == 2
        assert refreshed.last_used_at is not None

        recent = storage.get_recent_targets(limit=10)
        assert len(recent) == 2
        assert recent[0]["address"] == "9.9.9.9"
        assert recent[0]["use_count"] == 1
        assert recent[0]["saved_id"] is None
        assert recent[0]["label"] == ""
        assert recent[0]["pinned"] is False

        assert recent[1]["address"] == "1.1.1.1"
        assert recent[1]["use_count"] == 2
        assert recent[1]["saved_id"] == saved.id
        assert recent[1]["label"] == "Cloudflare"
        assert recent[1]["category"] == "dns"
        assert recent[1]["pinned"] is True

        limited = storage.get_recent_targets(limit=1)
        assert len(limited) == 1


def test_cli_targets_commands_and_resolution(tmp_path: Path) -> None:
    db_file = tmp_path / "cli_targets.db"
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(f"db_path: {db_file.as_posix()}\n", encoding="utf-8")

    runner = CliRunner()

    res_help = runner.invoke(app, ["targets", "--help"])
    assert res_help.exit_code == 0
    help_out = _plain(res_help.stdout)
    assert "list" in help_out
    assert "add" in help_out
    assert "remove" in help_out

    res_add = runner.invoke(
        app,
        [
            "targets",
            "add",
            "1.1.1.1",
            "--label",
            "CF-DNS",
            "--category",
            "dns",
            "--pinned",
            "--config",
            str(cfg_file),
        ],
    )
    assert res_add.exit_code == 0
    assert "1.1.1.1" in _plain(res_add.stdout)

    res_list = runner.invoke(app, ["targets", "list", "--config", str(cfg_file)])
    assert res_list.exit_code == 0
    list_out = _plain(res_list.stdout)
    assert "1.1.1.1" in list_out
    assert "CF-DNS" in list_out

    assert _resolve_cli_target("cf-dns", cfg_file) == "1.1.1.1"
    assert _resolve_cli_target("8.8.8.8", cfg_file) == "8.8.8.8"
    assert _resolve_cli_target("cf-dns", tmp_path / "nonexistent.yaml") == "cf-dns"

    res_rm = runner.invoke(app, ["targets", "remove", "1", "--config", str(cfg_file)])
    assert res_rm.exit_code == 0
    assert "Removed saved target #1" in _plain(res_rm.stdout)

    res_rm_missing = runner.invoke(app, ["targets", "remove", "999", "--config", str(cfg_file)])
    assert res_rm_missing.exit_code == 1


_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[mK]")


def _plain(text: str) -> str:
    return _ANSI_RE.sub("", text)


def test_cli_traceroute_and_mtr_options(tmp_path: Path) -> None:
    runner = CliRunner()

    res_tr = runner.invoke(app, ["traceroute", "--help"])
    assert res_tr.exit_code == 0
    tr_help = _plain(res_tr.stdout)
    assert "--stop-after-timeouts" in tr_help
    assert "--max-hops" in tr_help

    res_mtr = runner.invoke(app, ["mtr", "--help"])
    assert res_mtr.exit_code == 0
    mtr_help = _plain(res_mtr.stdout)
    assert "--cycles" in mtr_help
    assert "--max-hops" in mtr_help

    with patch("stillup.diagnostics.iter_traceroute", return_value=iter([])) as mock_tr:
        res = runner.invoke(app, ["traceroute", "1.1.1.1"])
        assert res.exit_code == 0
        mock_tr.assert_called_once()
        _, kwargs = mock_tr.call_args
        assert kwargs["max_hops"] == 0
        assert kwargs["stop_after_timeouts"] == 5

    with patch("stillup.diagnostics.iter_mtr", return_value=iter([])) as mock_mtr:
        res = runner.invoke(app, ["mtr", "1.1.1.1", "--cycles", "0"])
        assert res.exit_code == 0
        mock_mtr.assert_called_once()
        _, kwargs = mock_mtr.call_args
        assert kwargs["cycles"] == 0
        assert kwargs["max_hops"] == 0
