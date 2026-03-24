from database.db import init_database, project_title_exists, save_project
from services.analysis_service import build_analysis_markdown
from services.fallback_analysis import generate_dummy_analysis


SAMPLE_PROJECTS = [
    {
        "title": "サンプル案件_北欧キッチン壁面",
        "space_type": "キッチン",
        "desired_impression": "明るく清潔で、少しやわらかい雰囲気",
        "tile_material": "磁器質",
        "tile_color": "ウォームホワイト",
        "tile_size": "75x150mm",
        "laying_pattern": "馬貼り",
        "grout_color": "ライトグレージュ",
        "budget": "18万円前後",
        "constraints": "油汚れが目立ちにくく、掃除性を確保したい",
        "notes": "サンプルデータ。やわらかさを出しつつ甘くしすぎない方向。",
    },
    {
        "title": "サンプル案件_ホテルライク洗面",
        "space_type": "洗面",
        "desired_impression": "上質で静かな高級感",
        "tile_material": "施釉タイル",
        "tile_color": "グレージュ",
        "tile_size": "100x300mm",
        "laying_pattern": "縦貼り",
        "grout_color": "同系色グレー",
        "budget": "22万円前後",
        "constraints": "既存ミラーと照明器具は残す",
        "notes": "サンプルデータ。縦方向の伸びでホテルライクに見せたい。",
    },
]


def insert_sample_projects() -> int:
    init_database()

    inserted = 0
    for project in SAMPLE_PROJECTS:
        if project_title_exists(project["title"]):
            continue
        analysis = generate_dummy_analysis(project, None)
        analysis["full_text"] = build_analysis_markdown(analysis)
        save_project(project, None, analysis)
        inserted += 1

    return inserted


def main() -> None:
    inserted = insert_sample_projects()
    print(f"Inserted {inserted} sample projects.")


if __name__ == "__main__":
    main()
