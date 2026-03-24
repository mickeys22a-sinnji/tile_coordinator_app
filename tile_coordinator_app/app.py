from __future__ import annotations

import streamlit as st

from database.db import save_project
from services.analysis_service import SPACE_TYPE_OPTIONS, analyze_project
from services.file_storage import save_uploaded_image
from services.ui_helpers import (
    configure_page,
    get_active_image_input,
    get_current_form_data,
    render_analysis_result,
    render_page_intro,
)


configure_page("新規分析")

st.session_state.setdefault("current_analysis", None)
st.session_state.setdefault("current_analysis_source", None)
st.session_state.setdefault("current_analysis_warning", None)
st.session_state.setdefault("current_image_path", None)
st.session_state.setdefault("current_form_snapshot", None)
st.session_state.setdefault("saved_project_id", None)

render_page_intro(
    "新規分析",
    "空間画像とタイル条件を入力し、提案の方向性を整理します。APIキー未設定でもダミー分析で画面確認できます。",
)

with st.form("analysis_form", clear_on_submit=False):
    st.markdown("### 1. 空間画像")
    st.camera_input("その場で撮影", key="form_camera_image")
    st.file_uploader(
        "写真ライブラリまたはファイルから選択",
        type=["png", "jpg", "jpeg", "webp"],
        key="form_uploaded_image",
    )
    st.caption("iPhone Safari では、撮影または写真ライブラリからの選択が使えます。")

    active_image = get_active_image_input()
    if active_image is not None:
        st.image(active_image, use_container_width=True)
    else:
        st.info("画像を選ぶとここにプレビューが表示されます。")

    with st.expander("2. 案件基本情報", expanded=True):
        st.text_input("案件タイトル", key="form_title", placeholder="例: 港区M様 キッチン壁面提案")
        st.selectbox("空間タイプ", SPACE_TYPE_OPTIONS, key="form_space_type")
        st.text_input(
            "顧客が求める印象",
            key="form_desired_impression",
            placeholder="例: 清潔感、上質感、やわらかい雰囲気",
        )

    with st.expander("3. タイル条件", expanded=True):
        st.text_input("タイルの素材", key="form_tile_material", placeholder="例: 磁器質")
        st.text_input("タイルの色", key="form_tile_color", placeholder="例: グレージュ")
        st.text_input("タイルのサイズ", key="form_tile_size", placeholder="例: 75x150mm")
        st.text_input("貼り方", key="form_laying_pattern", placeholder="例: 馬貼り")
        st.text_input("目地色", key="form_grout_color", placeholder="例: ライトグレー")
        st.text_input("予算", key="form_budget", placeholder="例: 15万円台")

    with st.expander("4. 制約と自分用メモ", expanded=False):
        st.text_area(
            "制約条件",
            key="form_constraints",
            height=110,
            placeholder="例: 既存設備は残す、目地汚れが目立ちにくいこと",
        )
        st.text_area(
            "自分用メモ",
            key="form_notes",
            height=110,
            placeholder="施工面で気になる点、現場メモ、顧客の反応など",
        )

    submitted = st.form_submit_button("分析を実行", type="primary", use_container_width=True)


if submitted:
    form_data = get_current_form_data()
    uploaded_image = get_active_image_input()

    missing_fields = []
    if not form_data["title"].strip():
        missing_fields.append("案件タイトル")
    if not form_data["desired_impression"].strip():
        missing_fields.append("顧客が求める印象")
    if not form_data["tile_material"].strip():
        missing_fields.append("タイルの素材")
    if not form_data["tile_color"].strip():
        missing_fields.append("タイルの色")
    if uploaded_image is None:
        missing_fields.append("空間画像")

    if missing_fields:
        st.error("入力不足があります: " + "、".join(missing_fields))
    else:
        try:
            with st.spinner("分析を実行しています..."):
                saved_image_path = save_uploaded_image(uploaded_image, form_data["title"])
                analysis, source_label, warning_message = analyze_project(form_data, saved_image_path)

            st.session_state["current_analysis"] = analysis
            st.session_state["current_analysis_source"] = source_label
            st.session_state["current_analysis_warning"] = warning_message
            st.session_state["current_image_path"] = saved_image_path
            st.session_state["current_form_snapshot"] = form_data
            st.session_state["saved_project_id"] = None
        except Exception as exc:
            st.error("分析処理でエラーが発生しました。入力内容を確認してから再度お試しください。")
            st.exception(exc)


current_analysis = st.session_state.get("current_analysis")
if current_analysis:
    snapshot = st.session_state.get("current_form_snapshot") or {}
    st.divider()
    render_analysis_result(
        current_analysis,
        st.session_state.get("current_analysis_source"),
        st.session_state.get("current_analysis_warning"),
    )
    if st.button("この分析結果を保存", type="primary", use_container_width=True):
        try:
            project_id = save_project(
                snapshot,
                st.session_state.get("current_image_path"),
                current_analysis,
            )
            st.session_state["saved_project_id"] = project_id
            st.success(f"案件を保存しました。案件ID: {project_id}")
        except Exception as exc:
            st.error("案件保存に失敗しました。データベース状態を確認してください。")
            st.exception(exc)

    saved_project_id = st.session_state.get("saved_project_id")
    if saved_project_id:
        if st.button("保存した案件を詳細表示", use_container_width=True):
            st.session_state["selected_project_id"] = saved_project_id
            st.switch_page("pages/2_project_detail.py")
    else:
        st.caption("保存すると案件詳細ページへ移動できます。")
