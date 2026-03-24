from __future__ import annotations

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = BASE_DIR / "uploads"
DATABASE_DIR = BASE_DIR / "database"
PROMPTS_DIR = BASE_DIR / "prompts"
ASSETS_DIR = BASE_DIR / "assets"

DB_PATH = DATA_DIR / "tile_coordinator.db"
STYLE_PATH = ASSETS_DIR / "style.css"
ANALYSIS_PROMPT_PATH = PROMPTS_DIR / "analysis_prompt.txt"


def ensure_app_directories() -> None:
    for path in (DATA_DIR, UPLOADS_DIR, DATABASE_DIR, PROMPTS_DIR, ASSETS_DIR):
        path.mkdir(parents=True, exist_ok=True)
