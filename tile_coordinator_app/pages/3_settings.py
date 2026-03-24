from __future__ import annotations

import streamlit as st
from dotenv import load_dotenv

from database.sample_data import insert_sample_projects
from services.openai_service import get_configured_model, has_api_key
from services.paths import DB_PATH, UPLOADS_DIR
from services.ui_helpers import configure_page, render_page_intro


configure_page("設定")
load_dotenv()

render_page_intro(
    "設定",
    "OpenAI APIキーの扱い、iPhoneでの使い方、サンプルデータ投入、保存場所の確認をまとめています。",
)

st.subheader("OpenAI APIキー")
if has_api_key():
    st.success(f"APIキーを検出しました。現在のモデル設定: {get_configured_model()}")
else:
    st.info("APIキー未設定です。現在はダミー分析モードで動作します。")

st.markdown(
    """
    1. ローカル実行では `.env.example` をコピーして `.env` を作成します。
    2. Community Cloud 公開時は GitHub に秘密情報を入れず、Secrets Management に設定します。
    3. キー名は `OPENAI_API_KEY`、モデル名は `OPENAI_MODEL` を使います。
    4. APIキー未設定でも、ダミー分析で画面確認と保存確認は可能です。
    """
)

st.code(
    "OPENAI_API_KEY=your_api_key_here\nOPENAI_MODEL=gpt-4.1-mini",
    language="bash",
)

st.caption("Community Cloud では `.streamlit/secrets.toml` をGitHubへ入れず、管理画面の Secrets に同じキー名で設定します。")
with st.expander("Secrets TOML 形式の例", expanded=False):
    st.code(
        'OPENAI_API_KEY = "your_api_key_here"\nOPENAI_MODEL = "gpt-4.1-mini"',
        language="toml",
    )

st.subheader("使い方")
st.markdown(
    """
    1. 新規分析ページで画像と案件情報を入力します。
    2. 分析を実行して内容を確認します。
    3. 問題なければ保存し、案件一覧や案件詳細から再確認します。
    4. 案件詳細ページでは自分用メモを追記できます。
    """
)

st.subheader("iPhoneで使うとき")
st.markdown(
    """
    1. Safari でアプリURLを開きます。
    2. 新規分析ページでは `その場で撮影` または `写真ライブラリまたはファイルから選択` を使います。
    3. 分析結果は折りたたみを開きながら確認します。
    4. 公開後は Safari の共有メニューから `ホーム画面に追加` できます。
    """
)

st.subheader("サンプルデータ")
if st.button("サンプルデータを読み込む", type="primary"):
    try:
        inserted = insert_sample_projects()
        if inserted:
            st.success(f"{inserted}件のサンプル案件を追加しました。")
        else:
            st.warning("サンプル案件はすでに読み込み済みです。")
    except Exception as exc:
        st.error("サンプルデータの読み込みに失敗しました。")
        st.exception(exc)

st.subheader("保存場所")
st.markdown(
    f"""
    - SQLiteデータベース: `{DB_PATH}`
    - アップロード画像: `{UPLOADS_DIR}`
    - 保存形式: SQLite とローカル画像ファイル
    """
)

st.subheader("補足")
st.caption(
    "Windows ローカル実行と Community Cloud 公開の両方を見据えた MVP です。現在の保存方式は SQLite です。"
)
