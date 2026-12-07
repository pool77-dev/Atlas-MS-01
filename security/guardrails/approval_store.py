import hashlib
import json
import os
import sqlite3
import time
import uuid
from pathlib import Path


class ApprovalStore:
    """One-time, exact-payload human approvals backed by a local SQLite DB."""

    def __init__(self, db_path, ttl_seconds=900):
        self.db_path = Path(db_path).expanduser()
        self.db_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        try:
            os.chmod(self.db_path.parent, 0o700)
        except OSError:
            pass
        self.ttl_seconds = int(ttl_seconds)
        if self.ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")
        self._initialize()

    @staticmethod
    def _canonical(payload):
        return json.dumps(
            payload if payload is not None else {},
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )

    @classmethod
    def _digest(cls, payload):
        return hashlib.sha256(cls._canonical(payload).encode("utf-8")).hexdigest()

    def _connect(self):
        conn = sqlite3.connect(str(self.db_path), timeout=10, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=10000")
        return conn

    def _initialize(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS approvals (
                    request_id TEXT PRIMARY KEY,
                    action TEXT NOT NULL,
                    tool TEXT NOT NULL,
                    principal TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    payload_sha256 TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN
                        ('pending','approved','rejected','consumed','expired')),
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL,
                    decided_at REAL,
                    decided_by TEXT
                )
            """)
        try:
            os.chmod(self.db_path, 0o600)
        except OSError:
            pass

    def request(self, action, tool, principal, payload):
        payload_json = self._canonical(payload)
        now = time.time()
        request_id = str(uuid.uuid4())
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO approvals
                (request_id, action, tool, principal, payload_json,
                 payload_sha256, status, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?, ?, 'pending', ?, ?)""",
                (request_id, action, tool, principal, payload_json,
                 self._digest(payload), now, now + self.ttl_seconds),
            )
        try:
            os.chmod(self.db_path, 0o600)
        except OSError:
            pass
        return request_id

    def list_pending(self):
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                "UPDATE approvals SET status='expired' "
                "WHERE status='pending' AND expires_at <= ?", (now,)
            )
            rows = conn.execute(
                """SELECT request_id, action, tool, principal, payload_json,
                          created_at, expires_at, status
                   FROM approvals WHERE status='pending'
                   ORDER BY created_at"""
            ).fetchall()
        return [dict(row) for row in rows]

    def get(self, request_id):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM approvals WHERE request_id=?", (request_id,)
            ).fetchone()
        return dict(row) if row else None

    def approve(self, request_id, approver):
        if not isinstance(approver, str) or not approver.strip():
            raise ValueError("An explicit approver identity is required")
        now = time.time()
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT status, expires_at FROM approvals WHERE request_id=?",
                (request_id,),
            ).fetchone()
            if not row:
                conn.rollback()
                return False, "request_not_found"
            if row["status"] != "pending":
                conn.rollback()
                return False, f"request_{row['status']}"
            if row["expires_at"] <= now:
                conn.execute(
                    "UPDATE approvals SET status='expired' WHERE request_id=?",
                    (request_id,),
                )
                conn.commit()
                return False, "request_expired"
            conn.execute(
                """UPDATE approvals SET status='approved', decided_at=?,
                   decided_by=? WHERE request_id=? AND status='pending'""",
                (now, approver.strip(), request_id),
            )
            conn.commit()
        return True, "approved"

    def reject(self, request_id, approver):
        if not isinstance(approver, str) or not approver.strip():
            raise ValueError("An explicit approver identity is required")
        now = time.time()
        with self._connect() as conn:
            cur = conn.execute(
                """UPDATE approvals SET status='rejected', decided_at=?,
                   decided_by=? WHERE request_id=? AND status='pending'
                   AND expires_at > ?""",
                (now, approver.strip(), request_id, now),
            )
            return (cur.rowcount == 1, "rejected" if cur.rowcount == 1 else "not_pending_or_expired")

    def consume(self, request_id, action, tool, principal, payload):
        """Atomically consume approval only for the exact approved request."""
        now = time.time()
        digest = self._digest(payload)
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM approvals WHERE request_id=?", (request_id,)
            ).fetchone()
            if not row:
                conn.rollback()
                return False, "approval_not_found"
            if row["status"] != "approved":
                conn.rollback()
                return False, f"approval_{row['status']}"
            if row["expires_at"] <= now:
                conn.execute(
                    "UPDATE approvals SET status='expired' WHERE request_id=?",
                    (request_id,),
                )
                conn.commit()
                return False, "approval_expired"
            exact = (
                row["action"] == action
                and row["tool"] == tool
                and row["principal"] == principal
                and row["payload_sha256"] == digest
            )
            if not exact:
                conn.rollback()
                return False, "approval_binding_mismatch"
            conn.execute(
                "UPDATE approvals SET status='consumed' WHERE request_id=?",
                (request_id,),
            )
            conn.commit()
        return True, "approval_consumed"
