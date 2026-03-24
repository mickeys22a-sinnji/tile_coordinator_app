from __future__ import annotations

import streamlit as st

from database.db import get_project, list_projects, update_project_notes
from services.ui_helpers import (
    configure_page,
    render_analysis_result,
    render_page_intro,
    render_project_metadata,
)


configure_page("案件詳細")

render_page_intro(
    "案件詳細",
    "保存済み案件の内容と分析結果を再表示します。自分用メモの更新もここで行えます。",
)

try:
    available_projects = list_projects()
except Exception as exc:
    st.error("案件一覧の読み込みに失敗しました。")
    st.exception(exc)
    st.stop()

if not available_projects:
    st.info("保存済み案件がありません。新規分析ページから案件を作成してください。")
    st.stop()

available_ids = [project["id"] for project in available_projects]
default_project_id = st.session_state.get("selected_project_id")
if default_project_id not in available_ids:
    default_project_id = available_ids[0]

selected_project_id = st.selectbox(
    "表示する案件",
    options=available_ids,
    index=available_ids.index(default_project_id),
    format_func=lambda project_id: f"#{project_id} | {next(item['title'] for item in available_projects if item['id'] == project_id)}",
)
st.session_state["selected_project_id"] = selected_project_id

project = get_project(int(selected_project_id))
if project is None:
    st.error("案件詳細を読み込めませんでした。")
    st.stop()

if st.button("案件一覧へ戻る", use_container_width=True):
    st.switch_page("pages/1_project_list.py")
if st.button("新規分析へ戻る", use_container_width=True):
    st.switch_page("app.py")

render_project_metadata(project)

if project.get("image_path"):
    st.markdown("### 保存画像")
    try:
        st.image(project["image_path"], use_container_width=True)
    except Exception as exc:
        st.warning(f"画像を表示できませんでした。保存パス: {project['image_path']}")
        st.caption(str(exc))

render_analysis_result(project["analysis"], "保存済み分析", None)

with st.expander("分析結果全文を開く", expanded=False):
    st.markdown(project["analysis_full_text"])

st.markdown("### 自分用メモ")
updated_notes = st.text_area("メモを更新", value=project.get("notes") or "", height=180)
if st.button("メモを保存", type="primary"):
    try:
        update_project_notes(project["id"], updated_notes)
        st.success("メモを更新しました。")
        st.rerun()
    except Exception as exc:
        st.error("メモ更新に失敗しました。")
        st.exception(exc)
