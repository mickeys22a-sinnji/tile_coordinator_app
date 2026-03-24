from __future__ import annotations

import json
import sqlite3
from datetime import datetime

from services.paths import DB_PATH, ensure_app_directories


CREATE_PROJECTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    title TEXT NOT NULL,
    space_type TEXT NOT NULL,
    desired_impression TEXT NOT NULL,
    tile_info_json TEXT NOT NULL,
    budget TEXT,
    constraints_text TEXT,
    notes TEXT,
    image_path TEXT,
    analysis_json TEXT NOT NULL,
    analysis_full_text TEXT NOT NULL,
    strengths_json TEXT NOT NULL,
    weaknesses_json TEXT NOT NULL,
    improvements_json TEXT NOT NULL
);
"""


def get_connection() -> sqlite3.Connection:
    ensure_app_directories()
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_database() -> None:
    with get_connection() as connection:
        connection.execute(CREATE_PROJECTS_TABLE_SQL)
        connection.commit()


def save_project(form_data: dict, image_path: str | None, analysis: dict) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    tile_info = {
        "tile_material": form_data.get("tile_material", ""),
        "tile_color": form_data.get("tile_color", ""),
        "tile_size": form_data.get("tile_size", ""),
        "laying_pattern": form_data.get("laying_pattern", ""),
        "grout_color": form_data.get("grout_color", ""),
    }

    payload = (
        now,
        now,
        form_data.get("title", ""),
        form_data.get("space_type", ""),
        form_data.get("desired_impression", ""),
        json.dumps(tile_info, ensure_ascii=False),
        form_data.get("budget", ""),
        form_data.get("constraints", ""),
        form_data.get("notes", ""),
        image_path,
        json.dumps(analysis, ensure_ascii=False),
        analysis.get("full_text", ""),
        json.dumps(analysis.get("strengths", []), ensure_ascii=False),
        json.dumps(analysis.get("weaknesses", []), ensure_ascii=False),
        json.dumps(analysis.get("improvements", []), ensure_ascii=False),
    )

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO projects (
                created_at,
                updated_at,
                title,
                space_type,
                desired_impression,
                tile_info_json,
                budget,
                constraints_text,
                notes,
                image_path,
                analysis_json,
                analysis_full_text,
                strengths_json,
                weaknesses_json,
                improvements_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            payload,
        )
        connection.commit()
        return int(cursor.lastrowid)


def list_projects(filters: dict | None = None) -> list[dict]:
    filters = filters or {}
    query = """
        SELECT id, created_at, updated_at, title, space_type, desired_impression, budget
        FROM projects
        WHERE 1=1
    """
    params: list[str] = []

    title = (filters.get("title") or "").strip()
    if title:
        query += " AND title LIKE ?"
        params.append(f"%{title}%")

    space_type = (filters.get("space_type") or "").strip()
    if space_type:
        query += " AND space_type = ?"
        params.append(space_type)

    impression = (filters.get("desired_impression") or "").strip()
    if impression:
        query += " AND desired_impression LIKE ?"
        params.append(f"%{impression}%")

    start_date = filters.get("start_date")
    if start_date:
        query += " AND date(created_at) >= date(?)"
        params.append(str(start_date))

    end_date = filters.get("end_date")
    if end_date:
        query += " AND date(created_at) <= date(?)"
        params.append(str(end_date))

    query += " ORDER BY updated_at DESC"

    with get_connection() as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def get_project(project_id: int) -> dict | None:
    with get_connection() as connection:
        row = connection.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    if row is None:
        return None

    record = dict(row)
    tile_info = json.loads(record.pop("tile_info_json") or "{}")
    analysis = json.loads(record.pop("analysis_json") or "{}")
    strengths = json.loads(record.pop("strengths_json") or "[]")
    weaknesses = json.loads(record.pop("weaknesses_json") or "[]")
    improvements = json.loads(record.pop("improvements_json") or "[]")

    record.update(tile_info)
    record["analysis"] = analysis
    record["strengths"] = strengths
    record["weaknesses"] = weaknesses
    record["improvements"] = improvements
    record["constraints"] = record.pop("constraints_text")
    return record


def update_project_notes(project_id: int, notes: str) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection() as connection:
        connection.execute(
            "UPDATE projects SET notes = ?, updated_at = ? WHERE id = ?",
            (notes, now, project_id),
        )
        connection.commit()


def project_title_exists(title: str) -> bool:
    with get_connection() as connection:
        row = connection.execute("SELECT 1 FROM projects WHERE title = ? LIMIT 1", (title,)).fetchone()
    return row is not None
