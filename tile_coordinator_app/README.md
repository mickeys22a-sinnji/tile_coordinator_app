# Tile Coordinator Assistant MVP

タイル提案の分析、保存、一覧確認を 1 つにまとめた `Streamlit + SQLite` ベースの MVP です。

この版では次を重視しています。

- iPhone の Safari でも見やすい 1 カラム中心の画面
- OpenAI API キーがなくてもダミー分析で画面確認できること
- GitHub に上げやすいこと
- Streamlit Community Cloud に公開しやすいこと

## 何ができるか

- 空間画像のアップロード
- iPhone からの撮影入力
- タイル条件の入力
- デザイン分析結果の表示
- 強み、弱み、改善案の整理表示
- SQLite への保存
- 保存案件一覧の確認
- 保存案件詳細の再表示
- 自分用メモの更新

## 実装方針

- 画面は `Streamlit` の複数ページ構成
- データ保存は Python 標準の `sqlite3`
- OpenAI 連携は `services/openai_service.py` に分離
- API キー未設定時はダミー分析へ自動フォールバック
- iPhone では縦スクロール中心で使えるよう、カード表示と折りたたみを多用

## フォルダ構成

```text
tile_coordinator_app/
|-- app.py
|-- .env.example
|-- .gitignore
|-- README.md
|-- requirements.txt
|-- .streamlit/
|   |-- config.toml
|   `-- secrets.toml.example
|-- assets/
|   |-- style.css
|   `-- .gitkeep
|-- data/
|   `-- .gitkeep
|-- database/
|   |-- __init__.py
|   |-- db.py
|   |-- init_db.py
|   `-- sample_data.py
|-- pages/
|   |-- 1_project_list.py
|   |-- 2_project_detail.py
|   `-- 3_settings.py
|-- prompts/
|   `-- analysis_prompt.txt
|-- services/
|   |-- __init__.py
|   |-- analysis_service.py
|   |-- constants.py
|   |-- fallback_analysis.py
|   |-- file_storage.py
|   |-- openai_service.py
|   |-- paths.py
|   `-- ui_helpers.py
`-- uploads/
    `-- .gitkeep
```

## requirements.txt

使っている主な依存関係:

- `streamlit`
- `openai`
- `python-dotenv`
- `Pillow`
- `pandas`

`requirements.txt` はそのまま Community Cloud でも使えます。

## Windows でのローカル起動手順

前提:

- Windows 10 / 11
- Python 3.12

### 1. このフォルダを開く

PowerShell でプロジェクトフォルダへ移動します。

```powershell
cd C:\Users\user\Desktop\tile_coordinator_app
```

### 2. 仮想環境を作る

```powershell
py -3.12 -m venv .venv
```

`py` が使えない場合:

```powershell
python -m venv .venv
```

### 3. 仮想環境を有効化する

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. 必要なライブラリを入れる

```powershell
pip install -r requirements.txt
```

### 5. アプリを起動する

```powershell
streamlit run app.py
```

起動するとブラウザでアプリが開きます。

## iPhone で使う方法

### ローカル確認ではなく公開URLで使うのがおすすめ

iPhone から快適に使うなら、Streamlit Community Cloud に公開した URL を Safari で開く運用が分かりやすいです。

### iPhone Safari での使い方

1. Safari で公開URLを開きます。
2. 新規分析ページで `その場で撮影` か `写真ライブラリまたはファイルから選択` を使います。
3. 結果は折りたたみを開きながら確認します。
4. 必要なら保存して案件一覧や案件詳細で見直します。

### ホーム画面から開く方法

1. Safari でアプリを開きます。
2. 共有ボタンを押します。
3. `ホーム画面に追加` を選びます。
4. 次回からアイコンから開けます。

## API キーの置き場所

### 絶対に GitHub に入れないもの

- `.env`
- `.streamlit/secrets.toml`
- 実際の API キー文字列

このプロジェクトでは [`.gitignore`](./.gitignore) で除外する前提にしています。

### ローカル実行時

ローカルでは 2 通り使えます。

1. `.env.example` をコピーして `.env` を作る
2. `.streamlit/secrets.toml.example` を参考に `.streamlit/secrets.toml` を作る

`.env` の例:

```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

`.streamlit/secrets.toml` の例:

```toml
OPENAI_API_KEY = "your_api_key_here"
OPENAI_MODEL = "gpt-4.1-mini"
```

このアプリは `st.secrets` を先に読み、なければ `.env` を読みます。

### API キーなしで試す方法

API キーを入れなくても動きます。

- 画像を入れる
- フォームを入力する
- `分析を実行` を押す
- ダミー分析結果が出る
- そのまま保存できる

まず UI 確認をするだけなら、この方法で十分です。

## SQLite 初期化処理

アプリ起動時に自動で初期化されます。

手動で実行したい場合:

```powershell
python database/init_db.py
```

## サンプルデータ投入

設定ページの `サンプルデータを読み込む` ボタンで投入できます。

手動実行する場合:

```powershell
python database/sample_data.py
```

## 保存データの場所

- SQLite データベース: `data/tile_coordinator.db`
- アップロード画像: `uploads/`

保存される内容:

- 案件 ID
- 作成日
- 更新日
- タイトル
- 空間タイプ
- 顧客が求める印象
- タイル情報
- 予算
- 制約条件
- 自分用メモ
- 画像パス
- 分析結果全文
- 強み
- 弱み
- 改善案

## Community Cloud に公開する手順

このプロジェクトは `app.py` をエントリーポイントにして、そのまま Community Cloud に載せやすい構成にしています。

### 1. GitHub にアップロードする

初心者向けの流れ:

1. GitHub で新しいリポジトリを作ります。
2. このプロジェクトフォルダに `.env` や `.streamlit/secrets.toml` が入っていないことを確認します。
3. PowerShell でこのフォルダを開きます。
4. 以下を実行します。

```powershell
git init
git add .
git commit -m "Initial iPhone-friendly Streamlit MVP"
git branch -M main
git remote add origin https://github.com/YOUR_NAME/YOUR_REPO.git
git push -u origin main
```

### 2. Streamlit Community Cloud でデプロイする

1. Streamlit Community Cloud にログインします。
2. `New app` を選びます。
3. GitHub の対象リポジトリを選びます。
4. Branch は `main`、Main file path は `app.py` を指定します。
5. `Advanced settings` を開きます。
6. Secrets に以下の内容を入れます。

```toml
OPENAI_API_KEY = "your_api_key_here"
OPENAI_MODEL = "gpt-4.1-mini"
```

7. `Deploy` を押します。

### 3. 公開後の確認

1. まず PC で画面確認
2. 次に iPhone Safari で確認
3. 画像撮影、保存、一覧、詳細表示まで一通り試す

## GitHub に上げる前に確認すること

- `.env` を作っているなら Git 管理対象に入っていないか
- `.streamlit/secrets.toml` を作っているなら Git 管理対象に入っていないか
- `data/tile_coordinator.db` をコミットしていないか
- `uploads/` の実画像をコミットしていないか

## iPhone 対応で変えたこと

- 画面レイアウトを `centered` に変更
- 新規分析を 1 カラム中心へ変更
- iPhone 用に `camera_input` を追加
- フォームを折りたたみ区切りに変更
- 分析結果をカード + expander に整理
- 案件一覧をカード要約優先に変更
- 長い表は expander の中へ移動
- ボタンを押しやすいサイズに CSS で調整
- Community Cloud 用に `.streamlit/config.toml` と secrets 例を追加
- `.gitignore` を追加して秘密情報と一時ファイルを除外

## 公開前に必要な作業

- GitHub リポジトリを作る
- `.env` と `.streamlit/secrets.toml` をコミットしない
- Community Cloud の Secrets に API キーを設定する
- 必要なら OpenAI モデル名を調整する
- iPhone Safari で画像入力と保存の流れを確認する

## 公開後の使い方

- Safari で開く
- 必要ならホーム画面に追加する
- 新規分析で撮影または画像選択
- 結果を確認して保存
- 一覧から詳細を見直す
- メモを追記する

## 補足

- この構成は MVP としては扱いやすいです。
- ただし、今の保存先は SQLite なので、将来的に「複数端末で安定して長く使う」段階では外部DBへの移行を検討してください。これは現在の構成からの技術的な推奨です。
