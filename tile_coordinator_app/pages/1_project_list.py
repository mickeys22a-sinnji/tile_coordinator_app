from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import streamlit as st

from database.db import list_projects
from services.analysis_service import SPACE_TYPE_OPTIONS
from services.ui_helpers import configure_page, render_page_intro, render_project_summary_card


configure_page("案件一覧")

render_page_intro(
    "案件一覧",
    "保存済み案件を絞り込みながら確認できます。詳細確認したい案件を選ぶと案件詳細ページへ移動します。",
)

with st.expander("絞り込み条件", expanded=True):
    title_filter = st.text_input("タイトルで絞り込み")
    space_filter = st.selectbox(
        "空間タイプ",
        [""] + list(SPACE_TYPE_OPTIONS),
        format_func=lambda value: value or "すべて",
    )
    impression_filter = st.text_input("印象で絞り込み")
    use_date_filter = st.checkbox("日付で絞り込む")

    start_date = None
    end_date = None
    if use_date_filter:
        start_date = st.date_input("開始日", value=date.today() - timedelta(days=30))
        end_date = st.date_input("終了日", value=date.today())

        if start_date > end_date:
            st.error("開始日は終了日以前に設定してください。")
            st.stop()
    else:
        start_date = None
        end_date = None

try:
    projects = list_projects(
        {
            "title": title_filter,
            "space_type": space_filter,
            "desired_impression": impression_filter,
            "start_date": start_date,
            "end_date": end_date,
        }
    )
except Exception as exc:
    st.error("案件一覧の読み込みに失敗しました。データベース状態を確認してください。")
    st.exception(exc)
    st.stop()

if not projects:
    st.info("該当する案件はまだありません。新規分析ページから案件を作成してください。")
    st.stop()

st.caption(f"該当案件数: {len(projects)}件")

st.markdown("### 案件サマリー")
for project in projects:
    render_project_summary_card(project)
    if st.button(
        f"案件ID {project['id']} の詳細を開く",
        key=f"open_project_{project['id']}",
        use_container_width=True,
    ):
        st.session_state["selected_project_id"] = project["id"]
        st.switch_page("pages/2_project_detail.py")

with st.expander("表形式でも確認する", expanded=False):
    display_rows = [
        {
            "案件ID": row["id"],
            "作成日": row["created_at"][:10],
            "更新日": row["updated_at"][:10],
            "タイトル": row["title"],
            "空間タイプ": row["space_type"],
            "顧客が求める印象": row["desired_impression"],
            "予算": row["budget"] or "未入力",
        }
        for row in projects
    ]
    st.dataframe(pd.DataFrame(display_rows), use_container_width=True, hide_index=True)
