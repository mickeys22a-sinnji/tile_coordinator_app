from __future__ import annotations

from copy import deepcopy

from services.constants import SPACE_TYPE_OPTIONS as SPACE_TYPE_CHOICES
from services.fallback_analysis import generate_dummy_analysis
from services.openai_service import generate_openai_analysis, has_api_key


SPACE_TYPE_OPTIONS = SPACE_TYPE_CHOICES


def analyze_project(project_input: dict, image_path: str | None) -> tuple[dict, str, str | None]:
    if has_api_key():
        try:
            analysis = normalize_analysis(generate_openai_analysis(project_input, image_path), project_input)
            analysis["full_text"] = build_analysis_markdown(analysis)
            return analysis, "OpenAI", None
        except Exception as exc:
            fallback = normalize_analysis(generate_dummy_analysis(project_input, image_path), project_input)
            fallback["full_text"] = build_analysis_markdown(fallback)
            warning_message = (
                "OpenAI分析でエラーが発生したため、ダミー分析結果を表示しています。"
                f" 詳細: {exc}"
            )
            return fallback, "ダミー分析", warning_message

    fallback = normalize_analysis(generate_dummy_analysis(project_input, image_path), project_input)
    fallback["full_text"] = build_analysis_markdown(fallback)
    return fallback, "ダミー分析", "APIキー未設定のため、ローカルのダミー分析を表示しています。"


def normalize_analysis(raw_analysis: dict, project_input: dict) -> dict:
    analysis = deepcopy(raw_analysis)
    analysis_points = analysis.get("analysis_points") or {}

    return {
        "why_it_fits": str(analysis.get("why_it_fits") or "空間との相性説明は未生成です。"),
        "analysis_points": {
            "color_psychology": str(
                analysis_points.get("color_psychology") or "色彩心理の分析は未生成です。"
            ),
            "spatial_composition": str(
                analysis_points.get("spatial_composition") or "空間構成の分析は未生成です。"
            ),
            "material_characteristics": str(
                analysis_points.get("material_characteristics") or "素材特性の分析は未生成です。"
            ),
            "relationship_with_light": str(
                analysis_points.get("relationship_with_light")
                or "光との関係の分析は未生成です。"
            ),
            "trend_alignment": str(
                analysis_points.get("trend_alignment") or "トレンドとの整合性の分析は未生成です。"
            ),
        },
        "strengths": _normalize_string_list(
            analysis.get("strengths"),
            [
                "色と素材の方向性がまとまっています。",
                "空間タイプに対して違和感の少ない構成です。",
                "顧客へ説明しやすい提案軸があります。",
            ],
            3,
        ),
        "weaknesses": _normalize_string_list(
            analysis.get("weaknesses"),
            [
                "コストと意匠のバランス確認が必要です。",
                "目地や貼り方向の細部で印象差が出ます。",
                "現場条件によって納まり調整が必要です。",
            ],
            3,
        ),
        "improvements": _normalize_improvements(analysis.get("improvements"), project_input),
    }


def build_analysis_markdown(analysis: dict) -> str:
    improvement_lines = []
    for index, item in enumerate(analysis["improvements"], start=1):
        improvement_lines.append(
            "\n".join(
                [
                    f"{index}. {item['title']}",
                    f"   - 内容: {item['proposal']}",
                    f"   - 印象: {item['expected_impression']}",
                    f"   - コスト影響: {item['cost_impact']}",
                    f"   - 施工難易度影響: {item['difficulty_impact']}",
                    f"   - 顧客説明トーク: {item['customer_talk']}",
                ]
            )
        )

    return "\n\n".join(
        [
            "## なぜそのタイルデザインが空間に合うか",
            analysis["why_it_fits"],
            "## 分析観点",
            f"- 色彩心理: {analysis['analysis_points']['color_psychology']}",
            f"- 空間構成: {analysis['analysis_points']['spatial_composition']}",
            f"- 素材特性: {analysis['analysis_points']['material_characteristics']}",
            f"- 光との関係: {analysis['analysis_points']['relationship_with_light']}",
            f"- トレンドとの整合性: {analysis['analysis_points']['trend_alignment']}",
            "## 強み3点",
            "\n".join(f"- {item}" for item in analysis["strengths"]),
            "## 弱み3点",
            "\n".join(f"- {item}" for item in analysis["weaknesses"]),
            "## 改善案",
            "\n\n".join(improvement_lines),
        ]
    )


def _normalize_string_list(items, fallback_items: list[str], minimum: int) -> list[str]:
    values = [str(item).strip() for item in (items or []) if str(item).strip()]
    for fallback in fallback_items:
        if len(values) >= minimum:
            break
        values.append(fallback)
    return values[:minimum]


def _normalize_improvements(improvements, project_input: dict) -> list[dict]:
    normalized_items = []
    for raw_item in improvements or []:
        if not isinstance(raw_item, dict):
            continue
        normalized_items.append(
            {
                "title": str(raw_item.get("title") or "改善案"),
                "proposal": str(
                    raw_item.get("proposal")
                    or raw_item.get("description")
                    or "提案内容の補足が必要です。"
                ),
                "expected_impression": str(
                    raw_item.get("expected_impression") or "印象変化の補足が必要です。"
                ),
                "cost_impact": str(raw_item.get("cost_impact") or "コスト影響の補足が必要です。"),
                "difficulty_impact": str(
                    raw_item.get("difficulty_impact")
                    or raw_item.get("construction_difficulty")
                    or "施工難易度の補足が必要です。"
                ),
                "customer_talk": str(
                    raw_item.get("customer_talk") or "顧客説明トークの補足が必要です。"
                ),
            }
        )

    fallback_items = generate_dummy_analysis(project_input, None)["improvements"]
    for fallback in fallback_items:
        if len(normalized_items) >= 3:
            break
        normalized_items.append(fallback)

    return normalized_items
