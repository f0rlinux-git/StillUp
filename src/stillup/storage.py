"""SQLite WAL storage backend for StillUp measurements and incidents."""

from __future__ import annotations

import json
import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence


def utc_now_iso() -> str:
    """Return the current UTC timestamp formatted as ISO-8601."""
    return datetime.now(timezone.utc).isoformat()


def parse_iso_utc(value: str) -> datetime:
    """Parse an ISO-8601 timestamp string into a timezone-aware UTC datetime."""
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


@dataclass(slots=True)
class Measurement:
    """Single probe measurement row for a gateway or public target."""

    timestamp_utc: str
    target: str
    target_type: str  # "gateway" | "public" | "dns"
    rtt_ms: float | None
    jitter_ms: float | None
    packet_loss_pct: float
    status: str
    id: int | None = None
    profile_id: str = "default"


@dataclass(slots=True)
class Incident:
    """Tracked connectivity incident (ISP_OUTAGE, LOCAL_OUTAGE, DNS_OUTAGE, or DEGRADED_BURST)."""

    started_at: str
    ended_at: str | None
    duration_sec: float | None
    incident_type: str  # "ISP_OUTAGE" | "LOCAL_OUTAGE" | "DNS_OUTAGE" | "DEGRADED_BURST"
    max_rtt_ms: float | None
    avg_loss_pct: float
    resolved: bool
    id: int | None = None
    profile_id: str = "default"


class Storage:
    """Thread-safe SQLite storage manager running in WAL mode."""

    def __init__(self, db_path: str | Path = "data/stillup.db") -> None:
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        self._lock = threading.RLock()
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._initialize()

    def __enter__(self) -> Storage:
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        with self._lock:
            self._conn.close()

    def _initialize(self) -> None:
        """Configure SQLite pragmas (WAL mode) and ensure schema + indexes exist."""
        with self._lock:
            cur = self._conn.cursor()
            cur.execute("PRAGMA journal_mode=WAL;")
            cur.execute("PRAGMA synchronous=NORMAL;")
            cur.execute("PRAGMA busy_timeout=5000;")
            cur.executescript(
                """
                CREATE TABLE IF NOT EXISTS measurements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp_utc TEXT NOT NULL,
                    target TEXT NOT NULL,
                    target_type TEXT NOT NULL,
                    rtt_ms REAL,
                    jitter_ms REAL,
                    packet_loss_pct REAL NOT NULL,
                    status TEXT NOT NULL,
                    profile_id TEXT NOT NULL DEFAULT 'default'
                );

                CREATE INDEX IF NOT EXISTS idx_measurements_timestamp
                    ON measurements (timestamp_utc);

                CREATE INDEX IF NOT EXISTS idx_measurements_type_timestamp
                    ON measurements (target_type, timestamp_utc);

                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    started_at TEXT NOT NULL,
                    ended_at TEXT,
                    duration_sec REAL,
                    incident_type TEXT NOT NULL,
                    max_rtt_ms REAL,
                    avg_loss_pct REAL NOT NULL,
                    resolved INTEGER NOT NULL DEFAULT 0,
                    profile_id TEXT NOT NULL DEFAULT 'default'
                );

                CREATE INDEX IF NOT EXISTS idx_incidents_started_at
                    ON incidents (started_at);

                CREATE INDEX IF NOT EXISTS idx_incidents_resolved
                    ON incidents (resolved);

                CREATE TABLE IF NOT EXISTS incident_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    incident_id INTEGER NOT NULL,
                    captured_at_utc TEXT NOT NULL,
                    snapshot_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_incident_snapshots_incident_id
                    ON incident_snapshots (incident_id);
                """
            )
            for table in ("measurements", "incidents"):
                cols = {str(r["name"]) for r in cur.execute(f"PRAGMA table_info({table})").fetchall()}
                if "profile_id" not in cols:
                    cur.execute(f"ALTER TABLE {table} ADD COLUMN profile_id TEXT NOT NULL DEFAULT 'default'")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_measurements_profile_id ON measurements (profile_id)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_incidents_profile_id ON incidents (profile_id)")
            self._conn.commit()

    def get_journal_mode(self) -> str:
        """Return the active SQLite journal mode (e.g., 'wal')."""
        with self._lock:
            row = self._conn.execute("PRAGMA journal_mode;").fetchone()
            return str(row[0]).lower() if row else ""

    def insert_measurement(self, measurement: Measurement) -> int:
        """Insert a single measurement row and return its generated row ID."""
        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO measurements (
                    timestamp_utc, target, target_type, rtt_ms, jitter_ms, packet_loss_pct, status, profile_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    measurement.timestamp_utc,
                    measurement.target,
                    measurement.target_type,
                    measurement.rtt_ms,
                    measurement.jitter_ms,
                    measurement.packet_loss_pct,
                    measurement.status,
                    measurement.profile_id or "default",
                ),
            )
            self._conn.commit()
            return int(cur.lastrowid)

    def insert_measurements(self, measurements: Iterable[Measurement]) -> None:
        """Insert multiple measurement rows in a single atomic transaction."""
        rows = [
            (
                m.timestamp_utc,
                m.target,
                m.target_type,
                m.rtt_ms,
                m.jitter_ms,
                m.packet_loss_pct,
                m.status,
                m.profile_id or "default",
            )
            for m in measurements
        ]
        if not rows:
            return
        with self._lock:
            self._conn.executemany(
                """
                INSERT INTO measurements (
                    timestamp_utc, target, target_type, rtt_ms, jitter_ms, packet_loss_pct, status, profile_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
            self._conn.commit()

    def open_incident(
        self,
        started_at: str,
        incident_type: str,
        max_rtt_ms: float | None,
        avg_loss_pct: float,
        profile_id: str = "default",
    ) -> int:
        """Insert a new unresolved incident and return its row ID."""
        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO incidents (
                    started_at, ended_at, duration_sec, incident_type, max_rtt_ms, avg_loss_pct, resolved, profile_id
                ) VALUES (?, NULL, NULL, ?, ?, ?, 0, ?)
                """,
                (started_at, incident_type, max_rtt_ms, avg_loss_pct, profile_id or "default"),
            )
            self._conn.commit()
            return int(cur.lastrowid)

    def update_incident(
        self,
        incident_id: int,
        incident_type: str | None = None,
        max_rtt_ms: float | None = None,
        avg_loss_pct: float | None = None,
    ) -> None:
        """Update running metrics/type on an active incident."""
        clauses: list[str] = []
        params: list[object] = []
        if incident_type is not None:
            clauses.append("incident_type = ?")
            params.append(incident_type)
        if max_rtt_ms is not None:
            clauses.append("max_rtt_ms = ?")
            params.append(max_rtt_ms)
        if avg_loss_pct is not None:
            clauses.append("avg_loss_pct = ?")
            params.append(avg_loss_pct)
        if not clauses:
            return
        params.append(incident_id)
        with self._lock:
            self._conn.execute(
                f"UPDATE incidents SET {', '.join(clauses)} WHERE id = ?",
                params,
            )
            self._conn.commit()

    def close_incident(
        self,
        incident_id: int,
        ended_at: str,
        duration_sec: float,
        max_rtt_ms: float | None,
        avg_loss_pct: float,
    ) -> None:
        """Mark an incident as resolved with its end timestamp and total duration."""
        with self._lock:
            self._conn.execute(
                """
                UPDATE incidents
                SET ended_at = ?,
                    duration_sec = ?,
                    max_rtt_ms = ?,
                    avg_loss_pct = ?,
                    resolved = 1
                WHERE id = ?
                """,
                (ended_at, max(0.0, duration_sec), max_rtt_ms, avg_loss_pct, incident_id),
            )
            self._conn.commit()

    def get_open_incidents(self) -> list[Incident]:
        """Return all unresolved incidents ordered by start time ascending."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT id, started_at, ended_at, duration_sec, incident_type, max_rtt_ms, avg_loss_pct, resolved, profile_id
                FROM incidents
                WHERE resolved = 0
                ORDER BY started_at ASC
                """
            ).fetchall()
            return [self._row_to_incident(r) for r in rows]

    def get_measurements(
        self,
        start_utc: str | None = None,
        end_utc: str | None = None,
        target_type: str | None = None,
        profile_id: str | None = None,
    ) -> list[Measurement]:
        """Query measurements within an optional [start_utc, end_utc] window and optional profile_id."""
        clauses: list[str] = []
        params: list[object] = []
        if start_utc is not None:
            clauses.append("timestamp_utc >= ?")
            params.append(start_utc)
        if end_utc is not None:
            clauses.append("timestamp_utc <= ?")
            params.append(end_utc)
        if target_type is not None:
            clauses.append("target_type = ?")
            params.append(target_type)
        if profile_id and profile_id.strip().lower() != "all":
            clauses.append("profile_id = ?")
            params.append(profile_id.strip())

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._lock:
            rows = self._conn.execute(
                f"""
                SELECT id, timestamp_utc, target, target_type, rtt_ms, jitter_ms, packet_loss_pct, status, profile_id
                FROM measurements
                {where_sql}
                ORDER BY timestamp_utc ASC, id ASC
                """,
                params,
            ).fetchall()
            return [self._row_to_measurement(r) for r in rows]

    def get_latest_measurements(self) -> list[Measurement]:
        """Return the most recent measurement row for each distinct (target_type, target)."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT m.id, m.timestamp_utc, m.target, m.target_type, m.rtt_ms, m.jitter_ms, m.packet_loss_pct, m.status, m.profile_id
                FROM measurements m
                INNER JOIN (
                    SELECT target, target_type, MAX(id) AS max_id
                    FROM measurements
                    GROUP BY target, target_type
                ) latest ON m.id = latest.max_id
                ORDER BY CASE WHEN m.target_type = 'gateway' THEN 0 ELSE 1 END, m.target ASC
                """
            ).fetchall()
            return [self._row_to_measurement(r) for r in rows]

    def get_incidents(
        self,
        start_utc: str | None = None,
        end_utc: str | None = None,
        limit: int | None = None,
        profile_id: str | None = None,
    ) -> list[Incident]:
        """Query incidents overlapping an optional [start_utc, end_utc] window and optional profile_id."""
        clauses: list[str] = []
        params: list[object] = []
        if start_utc is not None:
            clauses.append("(ended_at IS NULL OR ended_at >= ?)")
            params.append(start_utc)
        if end_utc is not None:
            clauses.append("started_at <= ?")
            params.append(end_utc)
        if profile_id and profile_id.strip().lower() != "all":
            clauses.append("profile_id = ?")
            params.append(profile_id.strip())

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        limit_sql = f"LIMIT {int(limit)}" if limit is not None else ""
        order = "DESC" if limit is not None and start_utc is None and end_utc is None else "ASC"

        with self._lock:
            rows = self._conn.execute(
                f"""
                SELECT id, started_at, ended_at, duration_sec, incident_type, max_rtt_ms, avg_loss_pct, resolved, profile_id
                FROM incidents
                {where_sql}
                ORDER BY started_at {order}, id {order}
                {limit_sql}
                """,
                params,
            ).fetchall()
            return [self._row_to_incident(r) for r in rows]

    def get_profiles(self) -> list[str]:
        """Return sorted distinct non-empty profile IDs recorded in measurements or incidents."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT DISTINCT profile_id FROM measurements WHERE profile_id IS NOT NULL AND profile_id != ''
                UNION
                SELECT DISTINCT profile_id FROM incidents WHERE profile_id IS NOT NULL AND profile_id != ''
                ORDER BY profile_id ASC
                """
            ).fetchall()
            return [str(r[0]) for r in rows]

    def get_last_measurement_timestamp(self) -> str | None:
        """Return the latest measurement timestamp in ISO-8601, or None if empty."""
        with self._lock:
            row = self._conn.execute("SELECT MAX(timestamp_utc) FROM measurements").fetchone()
            return str(row[0]) if row and row[0] is not None else None

    def save_incident_snapshot(
        self,
        incident_id: int,
        snapshot_type: str,
        payload: Any,
        captured_at_utc: str | None = None,
    ) -> int:
        """Persist an auto-diagnostic snapshot (traceroute/apps) linked to *incident_id*."""
        ts = captured_at_utc or utc_now_iso()
        payload_json = payload if isinstance(payload, str) else json.dumps(payload, separators=(",", ":"))
        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO incident_snapshots (incident_id, captured_at_utc, snapshot_type, payload_json)
                VALUES (?, ?, ?, ?)
                """,
                (incident_id, ts, snapshot_type, payload_json),
            )
            self._conn.commit()
            return int(cur.lastrowid)

    def get_incident_snapshots(self, incident_id: int) -> list[dict[str, Any]]:
        """Return all diagnostic snapshots for *incident_id* ordered by capture time."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT id, incident_id, captured_at_utc, snapshot_type, payload_json
                FROM incident_snapshots
                WHERE incident_id = ?
                ORDER BY captured_at_utc ASC, id ASC
                """,
                (incident_id,),
            ).fetchall()
        results: list[dict[str, Any]] = []
        for row in rows:
            try:
                parsed = json.loads(str(row["payload_json"]))
            except json.JSONDecodeError:
                parsed = row["payload_json"]
            results.append(
                {
                    "id": int(row["id"]),
                    "incident_id": int(row["incident_id"]),
                    "captured_at_utc": str(row["captured_at_utc"]),
                    "snapshot_type": str(row["snapshot_type"]),
                    "payload": parsed,
                }
            )
        return results

    def prune_old_data(self, retention_days: int, now_utc: datetime | None = None) -> tuple[int, int]:
        """Delete measurements and resolved incidents older than *retention_days*.

        Returns (deleted_measurements, deleted_incidents).
        """
        if retention_days < 1:
            raise ValueError("retention_days must be at least 1.")
        ref = now_utc or datetime.now(timezone.utc)
        cutoff = (ref - timedelta(days=retention_days)).isoformat()
        with self._lock:
            cur_m = self._conn.execute(
                "DELETE FROM measurements WHERE timestamp_utc < ?",
                (cutoff,),
            )
            cur_i = self._conn.execute(
                "DELETE FROM incidents WHERE resolved = 1 AND COALESCE(ended_at, started_at) < ?",
                (cutoff,),
            )
            self._conn.commit()
            return (cur_m.rowcount, cur_i.rowcount)

    def get_db_stats(self) -> dict[str, Any]:
        """Return database file size, row counts, and SQLite journal mode."""
        with self._lock:
            m_count = int(self._conn.execute("SELECT COUNT(*) FROM measurements").fetchone()[0])
            i_count = int(self._conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0])
            s_count = int(self._conn.execute("SELECT COUNT(*) FROM incident_snapshots").fetchone()[0])
            j_mode = self.get_journal_mode()
            size_bytes = (
                Path(self.db_path).stat().st_size
                if self.db_path != ":memory:" and Path(self.db_path).exists()
                else 0
            )
            return {
                "db_path": self.db_path,
                "size_bytes": size_bytes,
                "measurements_count": m_count,
                "incidents_count": i_count,
                "snapshots_count": s_count,
                "journal_mode": j_mode,
            }

    def vacuum(self) -> int:
        """Run SQLite VACUUM safely under lock and return updated file size in bytes."""
        with self._lock:
            self._conn.execute("VACUUM;")
            self._conn.commit()
            return (
                Path(self.db_path).stat().st_size
                if self.db_path != ":memory:" and Path(self.db_path).exists()
                else 0
            )

    def backup_to(self, dest_path: str | Path) -> Path:
        """Create a consistent SQLite backup at *dest_path* using sqlite3.Connection.backup()."""
        target = Path(dest_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            dst = sqlite3.connect(target)
            try:
                self._conn.backup(dst)
            finally:
                dst.close()
        return target

    @staticmethod
    def _row_to_measurement(row: sqlite3.Row) -> Measurement:
        keys = row.keys()
        return Measurement(
            id=int(row["id"]),
            timestamp_utc=str(row["timestamp_utc"]),
            target=str(row["target"]),
            target_type=str(row["target_type"]),
            rtt_ms=float(row["rtt_ms"]) if row["rtt_ms"] is not None else None,
            jitter_ms=float(row["jitter_ms"]) if row["jitter_ms"] is not None else None,
            packet_loss_pct=float(row["packet_loss_pct"]),
            status=str(row["status"]),
            profile_id=str(row["profile_id"]) if "profile_id" in keys and row["profile_id"] else "default",
        )

    @staticmethod
    def _row_to_incident(row: sqlite3.Row) -> Incident:
        keys = row.keys()
        return Incident(
            id=int(row["id"]),
            started_at=str(row["started_at"]),
            ended_at=str(row["ended_at"]) if row["ended_at"] is not None else None,
            duration_sec=float(row["duration_sec"]) if row["duration_sec"] is not None else None,
            incident_type=str(row["incident_type"]),
            max_rtt_ms=float(row["max_rtt_ms"]) if row["max_rtt_ms"] is not None else None,
            avg_loss_pct=float(row["avg_loss_pct"]),
            resolved=bool(row["resolved"]),
            profile_id=str(row["profile_id"]) if "profile_id" in keys and row["profile_id"] else "default",
        )


def list_all_targets(measurements: Sequence[Measurement]) -> list[str]:
    """Return distinct target strings preserving gateway-first order."""
    seen: list[str] = []
    for m in measurements:
        if m.target not in seen:
            seen.append(m.target)
    return seen
