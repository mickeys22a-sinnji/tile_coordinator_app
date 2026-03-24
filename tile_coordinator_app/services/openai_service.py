from __future__ import annotations

import base64
import json
import mimetypes
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
import streamlit as st

from services.constants import DEFAULT_ANALYSIS_MODEL
from services.paths import ANALYSIS_PROMPT_PATH


load_dotenv()


def has_api_key() -> bool:
    return bool(_get_secret_value("OPENAI_API_KEY"))


def get_configured_model() -> str:
    return _get_secret_value("OPENAI_MODEL", DEFAULT_ANALYSIS_MODEL) or DEFAULT_ANALYSIS_MODEL


def generate_openai_analysis(project_input: dict, image_path: str | None) -> dict:
    api_key = _get_secret_value("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured.")

    prompt_text = ANALYSIS_PROMPT_PATH.read_text(encoding="utf-8")
    client = OpenAI(api_key=api_key)

    content_parts = [
        {
            "type": "input_text",
            "text": (
                "以下の案件情報をもとに分析してください。\n"
                f"{json.dumps(project_input, ensure_ascii=False, indent=2)}"
            ),
        }
    ]

    if image_path and Path(image_path).exists():
        content_parts.append(
            {
                "type": "input_image",
                "image_url": _image_to_data_url(image_path),
            }
        )

    response = client.responses.create(
        model=get_configured_model(),
        input=[
            {"role": "system", "content": prompt_text},
            {"role": "user", "content": content_parts},
        ],
        text={"format": {"type": "json_object"}},
    )
    return _parse_json_text(response.output_text)


def _image_to_data_url(image_path: str) -> str:
    mime_type, _ = mimetypes.guess_type(image_path)
    mime_type = mime_type or "image/jpeg"
    encoded = base64.b64encode(Path(image_path).read_bytes()).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"


def _parse_json_text(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()
    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise ValueError("OpenAI response is not a JSON object.")
    return parsed


def _get_secret_value(key: str, default: str = "") -> str:
    try:
        value = st.secrets.get(key, "")
        if str(value).strip():
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(key, default).strip() or default
