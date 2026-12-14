"""Unit tests for SQLite WAL storage, queries, incidents, and retention pruning."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from stillup.storage import Measurement, Storage


def test_sqlite_wal_mode_and_schema(tmp_path) -> None:
    db_file = tmp_path / "stillup_test.db"
    storage = Storage(db_file)
    try:
        assert storage.get_journal_mode() == "wal"
        assert db_file.exists()
    finally:
        storage.close()


def test_insert_and_query_measurements(tmp_path) -> None:
    db_file = tmp_path / "measurements.db"
    storage = Storage(db_file)
    try:
        t0 = datetime(2026, 12, 14, 10, 0, 0, tzinfo=timezone.utc)
        rows = [
            Measurement(
                timestamp_utc=t0.isoformat(),
                target="192.168.1.1",
                target_type="gateway",
                rtt_ms=1.8,
                jitter_ms=0.2,
                packet_loss_pct=0.0,
                status="OK",
            ),
            Measurement(
                timestamp_utc=t0.isoformat(),
                target="1.1.1.1",
                target_type="public",
                rtt_ms=19.5,
                jitter_ms=1.1,
                packet_loss_pct=0.0,
                status="OK",
            ),
            Measurement(
                timestamp_utc=(t0 + timedelta(minutes=5)).isoformat(),
                target="1.1.1.1",
                target_type="public",
                rtt_ms=22.0,
                jitter_ms=1.4,
                packet_loss_pct=0.0,
                status="OK",
            ),
        ]
        storage.insert_measurements(rows)

        all_pub = storage.get_measurements(target_type="public")
        assert len(all_pub) == 2
        assert all_pub[0].rtt_ms == 19.5
        assert all_pub[1].rtt_ms == 22.0

        windowed = storage.get_measurements(
            start_utc=(t0 + timedelta(minutes=1)).isoformat(),
            end_utc=(t0 + timedelta(minutes=10)).isoformat(),
        )
        assert len(windowed) == 1
        assert windowed[0].rtt_ms == 22.0

        latest = storage.get_latest_measurements()
        assert len(latest) == 2
        assert latest[0].target_type == "gateway"
        assert latest[1].rtt_ms == 22.0
    finally:
        storage.close()


def test_incident_lifecycle_and_pruning(tmp_path) -> None:
    db_file = tmp_path / "incidents.db"
    storage = Storage(db_file)
    try:
        now = datetime(2026, 12, 14, 12, 0, 0, tzinfo=timezone.utc)
        old_ts = (now - timedelta(days=100)).isoformat()
        recent_ts = (now - timedelta(hours=2)).isoformat()

        # Insert old and recent measurements
        storage.insert_measurement(
            Measurement(
                timestamp_utc=old_ts,
                target="1.1.1.1",
                target_type="public",
                rtt_ms=20.0,
                jitter_ms=1.0,
                packet_loss_pct=0.0,
                status="OK",
            )
        )
        storage.insert_measurement(
            Measurement(
                timestamp_utc=recent_ts,
                target="1.1.1.1",
                target_type="public",
                rtt_ms=21.0,
                jitter_ms=1.2,
                packet_loss_pct=0.0,
                status="OK",
            )
        )

        # Open and close an old incident
        old_inc_id = storage.open_incident(
            started_at=old_ts,
            incident_type="ISP_OUTAGE",
            max_rtt_ms=None,
            avg_loss_pct=100.0,
        )
        storage.close_incident(
            incident_id=old_inc_id,
            ended_at=(now - timedelta(days=100) + timedelta(minutes=5)).isoformat(),
            duration_sec=300.0,
            max_rtt_ms=None,
            avg_loss_pct=100.0,
        )

        # Open a recent unresolved incident
        active_id = storage.open_incident(
            started_at=recent_ts,
            incident_type="DEGRADED_BURST",
            max_rtt_ms=150.0,
            avg_loss_pct=10.0,
        )
        storage.update_incident(active_id, max_rtt_ms=210.0, avg_loss_pct=15.0)

        open_list = storage.get_open_incidents()
        assert len(open_list) == 1
        assert open_list[0].id == active_id
        assert open_list[0].max_rtt_ms == 210.0

        deleted_m, deleted_i = storage.prune_old_data(retention_days=90, now_utc=now)
        assert deleted_m == 1
        assert deleted_i == 1
        assert len(storage.get_measurements()) == 1
        assert len(storage.get_incidents()) == 1
    finally:
        storage.close()


def test_incident_snapshots_crud(tmp_path) -> None:
    db_file = tmp_path / "snapshots.db"
    storage = Storage(db_file)
    try:
        inc_id = storage.open_incident(
            started_at="2026-12-14T16:00:00+00:00",
            incident_type="ISP_OUTAGE",
            max_rtt_ms=None,
            avg_loss_pct=100.0,
        )
        sid1 = storage.save_incident_snapshot(
            incident_id=inc_id,
            snapshot_type="apps",
            payload={"total_active_connections": 5, "apps": []},
            captured_at_utc="2026-12-14T16:00:01+00:00",
        )
        sid2 = storage.save_incident_snapshot(
            incident_id=inc_id,
            snapshot_type="traceroute",
            payload={"target": "1.1.1.1", "hops": [{"hop": 1, "ip": "192.168.1.1"}]},
            captured_at_utc="2026-12-14T16:00:02+00:00",
        )
        assert sid1 > 0 and sid2 > sid1

        snaps = storage.get_incident_snapshots(inc_id)
        assert len(snaps) == 2
        assert snaps[0]["snapshot_type"] == "apps"
        assert snaps[0]["payload"]["total_active_connections"] == 5
        assert snaps[1]["snapshot_type"] == "traceroute"
        assert snaps[1]["payload"]["hops"][0]["ip"] == "192.168.1.1"
        assert storage.get_incident_snapshots(99999) == []
    finally:
        storage.close()


def test_profile_migration_and_filtering(tmp_path) -> None:
    import sqlite3

    # Create a legacy DB without profile_id column
    db_file = tmp_path / "legacy.db"
    conn = sqlite3.connect(db_file)
    conn.executescript(
        """
        CREATE TABLE measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp_utc TEXT NOT NULL,
            target TEXT NOT NULL,
            target_type TEXT NOT NULL,
            rtt_ms REAL,
            jitter_ms REAL,
            packet_loss_pct REAL NOT NULL,
            status TEXT NOT NULL
        );
        CREATE TABLE incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            started_at TEXT NOT NULL,
            ended_at TEXT,
            duration_sec REAL,
            incident_type TEXT NOT NULL,
            max_rtt_ms REAL,
            avg_loss_pct REAL NOT NULL,
            resolved INTEGER NOT NULL DEFAULT 0
        );
        """
    )
    conn.close()

    storage = Storage(db_file)
    try:
        now = datetime.now(timezone.utc).isoformat()
        storage.insert_measurement(
            Measurement(
                timestamp_utc=now,
                target="1.1.1.1",
                target_type="public",
                rtt_ms=15.0,
                jitter_ms=1.0,
                packet_loss_pct=0.0,
                status="OK",
                profile_id="prof_alpha12",
            )
        )
        storage.insert_measurement(
            Measurement(
                timestamp_utc=now,
                target="8.8.8.8",
                target_type="public",
                rtt_ms=25.0,
                jitter_ms=2.0,
                packet_loss_pct=0.0,
                status="OK",
                profile_id="prof_beta345",
            )
        )
        storage.open_incident(
            started_at=now,
            incident_type="ISP_OUTAGE",
            max_rtt_ms=None,
            avg_loss_pct=100.0,
            profile_id="prof_alpha12",
        )

        assert storage.get_profiles() == ["prof_alpha12", "prof_beta345"]
        assert len(storage.get_measurements(profile_id="all")) == 2
        assert len(storage.get_measurements(profile_id="prof_alpha12")) == 1
        assert storage.get_measurements(profile_id="prof_alpha12")[0].target == "1.1.1.1"
        assert len(storage.get_incidents(profile_id="prof_alpha12")) == 1
        assert len(storage.get_incidents(profile_id="prof_beta345")) == 0
    finally:
        storage.close()


def test_db_stats_vacuum_and_backup(tmp_path) -> None:
    db_file = tmp_path / "maint.db"
    backup_file = tmp_path / "backups" / "maint_copy.db"
    storage = Storage(db_file)
    try:
        storage.insert_measurement(
            Measurement(
                timestamp_utc=datetime.now(timezone.utc).isoformat(),
                target="1.1.1.1",
                target_type="public",
                rtt_ms=12.0,
                jitter_ms=0.5,
                packet_loss_pct=0.0,
                status="OK",
            )
        )
        stats = storage.get_db_stats()
        assert stats["measurements_count"] == 1
        assert stats["incidents_count"] == 0
        assert stats["snapshots_count"] == 0
        assert stats["journal_mode"] == "wal"
        assert stats["size_bytes"] > 0

        new_size = storage.vacuum()
        assert new_size > 0

        out_path = storage.backup_to(backup_file)
        assert out_path.exists()
        assert out_path.stat().st_size > 0

        restored = Storage(out_path)
        try:
            assert restored.get_db_stats()["measurements_count"] == 1
        finally:
            restored.close()
    finally:
        storage.close()
