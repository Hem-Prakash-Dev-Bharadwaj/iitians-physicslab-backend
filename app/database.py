"""SQLite persistence for student practical sessions, observations, and assessments."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path(__file__).resolve().parent.parent / "gseb_lab.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS experiment_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                roll_number TEXT DEFAULT '',
                practical_id TEXT NOT NULL,
                mode TEXT NOT NULL,
                observations_json TEXT NOT NULL,
                mean_resistance REAL,
                slope_resistance REAL,
                percentage_error REAL,
                score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS payment_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_key TEXT NOT NULL,
                student_name TEXT NOT NULL,
                contact TEXT NOT NULL,
                board TEXT NOT NULL,
                plan_type TEXT NOT NULL,
                lab_id TEXT NOT NULL,
                lab_title TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                utr_number TEXT NOT NULL,
                receipt_data_url TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                duration_months INTEGER DEFAULT 0,
                approved_at TEXT DEFAULT NULL,
                expires_at TEXT DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def save_session(
    student_name: str,
    roll_number: str,
    practical_id: str,
    mode: str,
    observations: List[Dict[str, Any]],
    mean_resistance: Optional[float],
    slope_resistance: Optional[float],
    percentage_error: Optional[float],
    score: Optional[float],
) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO experiment_sessions (
                student_name, roll_number, practical_id, mode,
                observations_json, mean_resistance, slope_resistance,
                percentage_error, score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                student_name,
                roll_number,
                practical_id,
                mode,
                json.dumps(observations),
                mean_resistance,
                slope_resistance,
                percentage_error,
                score,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_sessions(practical_id: Optional[str] = None) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        if practical_id:
            rows = conn.execute(
                "SELECT * FROM experiment_sessions WHERE practical_id = ? ORDER BY created_at DESC LIMIT 50",
                (practical_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM experiment_sessions ORDER BY created_at DESC LIMIT 50"
            ).fetchall()
    results = []
    for r in rows:
        item = dict(r)
        item["observations"] = json.loads(item.pop("observations_json"))
        results.append(item)
    return results


def create_payment_request(
    student_name: str,
    contact: str,
    board: str,
    plan_type: str,
    lab_id: str,
    lab_title: str,
    amount_inr: int,
    utr_number: str,
    receipt_data_url: str,
) -> int:
    user_key = contact.strip().lower()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO payment_requests (
                user_key, student_name, contact, board, plan_type,
                lab_id, lab_title, amount_inr, utr_number, receipt_data_url, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING')
            """,
            (
                user_key,
                student_name.strip(),
                contact.strip(),
                board,
                plan_type,
                lab_id,
                lab_title,
                amount_inr,
                utr_number.strip(),
                receipt_data_url,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_payment_requests() -> List[Dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM payment_requests ORDER BY created_at DESC LIMIT 200"
        ).fetchall()
    return [dict(r) for r in rows]


def approve_payment_request(request_id: int, duration_months: int) -> Optional[Dict[str, Any]]:
    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=30 * max(1, duration_months))
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE payment_requests
            SET status = 'ACTIVE',
                duration_months = ?,
                approved_at = ?,
                expires_at = ?
            WHERE id = ?
            """,
            (duration_months, now.isoformat(), expires.isoformat(), request_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM payment_requests WHERE id = ?", (request_id,)).fetchone()
    return dict(row) if row else None


def set_payment_status(request_id: int, status: str) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        conn.execute(
            "UPDATE payment_requests SET status = ? WHERE id = ?",
            (status, request_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM payment_requests WHERE id = ?", (request_id,)).fetchone()
    return dict(row) if row else None


def get_user_active_access(contact: str) -> Dict[str, Any]:
    user_key = contact.strip().lower()
    if not user_key:
        return {
            "has_all_access": False,
            "unlocked_boards": [],
            "unlocked_labs": [],
            "pending_count": 0,
            "pending_seconds_remaining": 0,
            "records": [],
        }
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, board, plan_type, lab_id, lab_title, amount_inr, status, duration_months, expires_at, created_at FROM payment_requests WHERE user_key = ? ORDER BY created_at DESC",
            (user_key,),
        ).fetchall()

        has_all = False
        unlocked_boards: List[str] = []
        unlocked_labs: List[str] = []
        pending_count = 0
        min_remaining_sec = 0
        records: List[Dict[str, Any]] = []

        for r in rows:
            item = dict(r)
            if item["status"] == "PENDING" and item.get("created_at"):
                try:
                    # SQLite CURRENT_TIMESTAMP is UTC 'YYYY-MM-DD HH:MM:SS'
                    created_dt = datetime.strptime(item["created_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                except ValueError:
                    try:
                        created_dt = datetime.fromisoformat(item["created_at"])
                        if created_dt.tzinfo is None:
                            created_dt = created_dt.replace(tzinfo=timezone.utc)
                    except ValueError:
                        created_dt = now
                elapsed_sec = (now - created_dt).total_seconds()
                if elapsed_sec >= 300:
                    # Auto-activate after 5 minutes (Admin can still deactivate if receipt is false)
                    expires = (now + timedelta(days=90)).isoformat()
                    conn.execute(
                        """
                        UPDATE payment_requests
                        SET status = 'ACTIVE', duration_months = 3, approved_at = ?, expires_at = ?
                        WHERE id = ? AND status = 'PENDING'
                        """,
                        (now_iso, expires, item["id"]),
                    )
                    conn.commit()
                    item["status"] = "ACTIVE"
                    item["duration_months"] = 3
                    item["expires_at"] = expires
                else:
                    rem = int(300 - elapsed_sec)
                    pending_count += 1
                    min_remaining_sec = rem if min_remaining_sec == 0 else min(min_remaining_sec, rem)

            records.append(item)
            if item["status"] == "ACTIVE":
                exp = item.get("expires_at")
                if not exp or exp > now_iso:
                    if item["plan_type"] == "all" or item["lab_id"] == "ALL":
                        has_all = True
                        unlocked_boards.append(item["board"])
                    else:
                        unlocked_labs.append(item["lab_id"])

    return {
        "has_all_access": has_all,
        "unlocked_boards": list(set(unlocked_boards)),
        "unlocked_labs": list(set(unlocked_labs)),
        "pending_count": pending_count,
        "pending_seconds_remaining": min_remaining_sec,
        "records": records,
    }
