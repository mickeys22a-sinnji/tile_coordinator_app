from __future__ import annotations

import re
from pathlib import Path
from uuid import uuid4

from services.paths import UPLOADS_DIR, ensure_app_directories


def save_uploaded_image(uploaded_file, title: str) -> str:
    ensure_app_directories()

    original_name = Path(uploaded_file.name)
    suffix = original_name.suffix.lower() or ".png"
    safe_title = re.sub(r"[^a-zA-Z0-9_-]+", "_", title).strip("_") or "project"
    filename = f"{safe_title}_{uuid4().hex[:8]}{suffix}"
    destination = UPLOADS_DIR / filename
    destination.write_bytes(uploaded_file.getbuffer())
    return str(destination)
