from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.schemas import FeedbackRecord, FeedbackRequest, MealAnalysisResponse


def database_path() -> Path:
    url = os.getenv("DATABASE_URL", "sqlite:///./glucometer.db")
    if url.startswith("sqlite:///"):
        return Path(url.replace("sqlite:///", "", 1))
    return Path("glucometer.db")


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(database_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              created_at TEXT NOT NULL,
              source TEXT NOT NULL,
              meal_label TEXT NOT NULL,
              payload TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              created_at TEXT NOT NULL,
              analysis_id INTEGER,
              meal_label TEXT NOT NULL,
              predicted_min_mgdl REAL,
              predicted_max_mgdl REAL,
              observed_delta_mgdl REAL NOT NULL,
              minutes_after_meal INTEGER NOT NULL,
              notes TEXT
            )
            """
        )


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def save_analysis(analysis: MealAnalysisResponse) -> MealAnalysisResponse:
    created_at = now_utc()
    payload = analysis.model_dump(mode="json")
    payload["created_at"] = created_at.isoformat()
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO analyses (created_at, source, meal_label, payload) VALUES (?, ?, ?, ?)",
            (created_at.isoformat(), analysis.source, analysis.meal_label, json.dumps(payload)),
        )
        analysis.id = int(cursor.lastrowid)
        analysis.created_at = created_at
    return analysis


def list_analyses(limit: int = 25) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, created_at, source, meal_label, payload FROM analyses ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    records = []
    for row in rows:
        payload = json.loads(row["payload"])
        payload["id"] = row["id"]
        payload["created_at"] = row["created_at"]
        records.append(payload)
    return records


def save_feedback(feedback: FeedbackRequest) -> FeedbackRecord:
    created_at = now_utc()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO feedback (
              created_at,
              analysis_id,
              meal_label,
              predicted_min_mgdl,
              predicted_max_mgdl,
              observed_delta_mgdl,
              minutes_after_meal,
              notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at.isoformat(),
                feedback.analysis_id,
                feedback.meal_label,
                feedback.predicted_min_mgdl,
                feedback.predicted_max_mgdl,
                feedback.observed_delta_mgdl,
                feedback.minutes_after_meal,
                feedback.notes,
            ),
        )

    return FeedbackRecord(id=int(cursor.lastrowid), created_at=created_at, **feedback.model_dump())


def list_feedback(limit: int = 25) -> list[FeedbackRecord]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM feedback ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        FeedbackRecord(
            id=row["id"],
            created_at=datetime.fromisoformat(row["created_at"]),
            analysis_id=row["analysis_id"],
            meal_label=row["meal_label"],
            predicted_min_mgdl=row["predicted_min_mgdl"],
            predicted_max_mgdl=row["predicted_max_mgdl"],
            observed_delta_mgdl=row["observed_delta_mgdl"],
            minutes_after_meal=row["minutes_after_meal"],
            notes=row["notes"],
        )
        for row in rows
    ]

