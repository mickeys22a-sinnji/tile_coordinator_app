from __future__ import annotations

import html

import streamlit as st
from dotenv import load_dotenv

from database.db import init_database
from services.paths import STYLE_PATH, ensure_app_directories


def configure_page(page_title: str) -> None:
    st.set_page_config(
        page_title=f"{page_title} | Tile Coordinator Assistant",
        page_icon="■",
        layout="centered",
    )
    load_dotenv()
    ensure_app_directories()
    init_database()
    _apply_styles()
    st.session_state.setdefault("selected_project_id", None)


def render_page_intro(title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="tc-hero">
            <div class="tc-eyebrow">Tile Coordinator Assistant</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_current_form_data() -> dict:
    return {
        "title": st.session_state.get("form_title", "").strip(),
        "space_type": st.session_state.get("form_space_type", "キッチン"),
        "desired_impression": st.session_state.get("form_desired_impression", "").strip(),
        "tile_material": st.session_state.get("form_tile_material", "").strip(),
        "tile_color": st.session_state.get("form_tile_color", "").strip(),
        "tile_size": st.session_state.get("form_tile_size", "").strip(),
        "laying_pattern": st.session_state.get("form_laying_pattern", "").strip(),
        "grout_color": st.session_state.get("form_grout_color", "").strip(),
        "budget": st.session_state.get("form_budget", "").strip(),
        "constraints": st.session_state.get("form_constraints", "").strip(),
        "notes": st.session_state.get("form_notes", "").strip(),
    }


def get_active_image_input():
    return st.session_state.get("form_camera_image") or st.session_state.get("form_uploaded_image")


def render_analysis_result(analysis: dict, source_label: str | None, warning_message: str | None) -> None:
    st.subheader("分析結果")
    if source_label:
        st.caption(f"分析ソース: {source_label}")
    if warning_message:
        st.warning(warning_message)

    _render_card("なぜそのタイルデザインが空間に合うか", analysis["why_it_fits"])

    with st.expander("分析観点", expanded=True):
        point_labels = [
            ("色彩心理", "color_psychology"),
            ("空間構成", "spatial_composition"),
            ("素材特性", "material_characteristics"),
            ("光との関係", "relationship_with_light"),
            ("トレンドとの整合性", "trend_alignment"),
        ]
        for label, key in point_labels:
            _render_card(label, analysis["analysis_points"][key], compact=True)

    with st.expander("強み3点", expanded=True):
        _render_list_card("強み3点", analysis["strengths"])

    with st.expander("弱み3点", expanded=False):
        _render_list_card("弱み3点", analysis["weaknesses"])

    st.markdown("### 改善案")
    for index, item in enumerate(analysis["improvements"], start=1):
        with st.expander(f"改善案 {index}: {item['title']}", expanded=index == 1):
            st.markdown(
                f"""
                <div class="tc-card">
                    <p><strong>提案内容:</strong> {html.escape(item["proposal"])}</p>
                    <p><strong>どんな印象になるか:</strong> {html.escape(item["expected_impression"])}</p>
                    <p><strong>コストへの影響:</strong> {html.escape(item["cost_impact"])}</p>
                    <p><strong>施工難易度への影響:</strong> {html.escape(item["difficulty_impact"])}</p>
                    <p><strong>顧客への説明トーク:</strong> {html.escape(item["customer_talk"])}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_project_metadata(project: dict) -> None:
    st.markdown("### 案件情報")
    _render_definition_card(
        "案件サマリー",
        [
            ("案件ID", str(project["id"])),
            ("作成日", project["created_at"][:10]),
            ("更新日", project["updated_at"][:10]),
        ],
    )
    _render_definition_card(
        "基本情報",
        [
            ("タイトル", project["title"]),
            ("空間タイプ", project["space_type"]),
            ("顧客が求める印象", project["desired_impression"]),
            ("予算", project["budget"] or "未入力"),
            ("制約条件", project["constraints"] or "未入力"),
        ],
    )
    _render_definition_card(
        "タイル情報",
        [
            ("素材", project["tile_material"] or "未入力"),
            ("色", project["tile_color"] or "未入力"),
            ("サイズ", project["tile_size"] or "未入力"),
            ("貼り方", project["laying_pattern"] or "未入力"),
            ("目地色", project["grout_color"] or "未入力"),
        ],
    )


def render_project_summary_card(project: dict) -> None:
    st.markdown(
        f"""
        <div class="tc-card">
            <h3>{html.escape(project["title"])}</h3>
            <p><strong>案件ID:</strong> {project["id"]}</p>
            <p><strong>更新日:</strong> {html.escape(project["updated_at"][:10])}</p>
            <p><strong>空間タイプ:</strong> {html.escape(project["space_type"])}</p>
            <p><strong>顧客が求める印象:</strong> {html.escape(project["desired_impression"])}</p>
            <p><strong>予算:</strong> {html.escape(project["budget"] or "未入力")}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _apply_styles() -> None:
    if not STYLE_PATH.exists():
        return
    st.markdown(f"<style>{STYLE_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def _render_card(title: str, content: str, compact: bool = False) -> None:
    class_name = "tc-card tc-card-compact" if compact else "tc-card"
    st.markdown(
        f"""
        <div class="{class_name}">
            <h3>{html.escape(title)}</h3>
            <p>{html.escape(content)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_list_card(title: str, items: list[str]) -> None:
    list_html = "".join(f"<li>{html.escape(item)}</li>" for item in items)
    st.markdown(
        f"""
        <div class="tc-card">
            <h3>{html.escape(title)}</h3>
            <ul>{list_html}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_definition_card(title: str, items: list[tuple[str, str]]) -> None:
    rows = "".join(
        f"<div class='tc-definition-row'><span>{html.escape(label)}</span><strong>{html.escape(value)}</strong></div>"
        for label, value in items
    )
    st.markdown(
        f"""
        <div class="tc-card">
            <h3>{html.escape(title)}</h3>
            <div class="tc-definition-list">{rows}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
