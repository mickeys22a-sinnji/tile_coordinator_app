from __future__ import annotations

from services.constants import SPACE_TYPE_OPTIONS


def generate_dummy_analysis(project_input: dict, image_path: str | None) -> dict:
    title = project_input.get("title") or "案件"
    space_type = project_input.get("space_type") or SPACE_TYPE_OPTIONS[0]
    desired = project_input.get("desired_impression") or "落ち着き"
    material = project_input.get("tile_material") or "タイル"
    color = project_input.get("tile_color") or "ニュートラルカラー"
    size = project_input.get("tile_size") or "標準サイズ"
    pattern = project_input.get("laying_pattern") or "シンプル貼り"
    grout = project_input.get("grout_color") or "近似色"
    budget = project_input.get("budget") or "予算未設定"
    constraints = project_input.get("constraints") or "大きな制約は未入力"

    why_it_fits = (
        f"{space_type}に対して、{material}の質感と{color}の色味が"
        f"『{desired}』という要望に素直につながるためです。"
        f"{pattern}と{grout}の組み合わせで面としてのまとまりを出しやすく、"
        "現場提案でも説明しやすい構成です。"
    )

    strengths = [
        f"{color}が空間全体の印象を整えやすく、{desired}を言語化しやすい。",
        f"{material}の表情が{space_type}の用途と相性が良く、提案理由を作りやすい。",
        f"{pattern}により視線誘導を作りやすく、{size}でも面のリズムをコントロールしやすい。",
    ]

    weaknesses = [
        f"{grout}の選定によっては、タイル輪郭が強く出て空間が硬く見える可能性がある。",
        f"{budget}の条件次第では、材料グレードや割付けの自由度が制限される恐れがある。",
        f"制約条件として『{constraints}』があるため、仕上がり優先と施工性の両立に調整が必要。",
    ]

    improvements = [
        {
            "title": "目地コントラストを少しだけ抑える",
            "proposal": (
                f"{grout}より半段階明るいか近似色の目地に調整し、"
                "面の連続性を高める案です。"
            ),
            "expected_impression": f"{desired}に加えて、より上品で静かな印象になります。",
            "cost_impact": "材料差は小さく、コスト影響は軽微です。",
            "difficulty_impact": "施工難易度は大きく変わらず、標準的に対応できます。",
            "customer_talk": "目地をなじませることで、空間全体がすっきり見えて家具や設備も引き立ちます。",
        },
        {
            "title": "貼り方向を整えて空間の見え方を補正する",
            "proposal": (
                f"{pattern}の方向性を壁面や動線に合わせて整理し、"
                "視覚的な広がりを調整する案です。"
            ),
            "expected_impression": f"{space_type}がより整って見え、{desired}の説得力が増します。",
            "cost_impact": "割付け検討が少し増えるため、軽度のコスト増が想定されます。",
            "difficulty_impact": "納まり確認が増えるため、施工難易度はやや上がります。",
            "customer_talk": "貼る向きを整えると、同じタイルでも空間の見え方が自然に良くなります。",
        },
        {
            "title": "アクセント範囲を限定して印象の芯を作る",
            "proposal": (
                f"{color}を主役にしつつ、見せ場になる面だけ密度を上げて"
                "提案の焦点を明確にする案です。"
            ),
            "expected_impression": "手仕事感と設計意図が伝わりやすく、提案の個性が出ます。",
            "cost_impact": "アクセント面の選び方によっては中程度のコスト増があります。",
            "difficulty_impact": "割付けと見切り調整が増えるため、施工難易度はやや上がります。",
            "customer_talk": "空間全部を主張させず、見せ場だけを整えると上質さが出しやすくなります。",
        },
    ]

    return {
        "why_it_fits": why_it_fits,
        "analysis_points": {
            "color_psychology": (
                f"{color}は『{desired}』の印象づくりに直結しやすく、"
                "顧客説明でも感覚と言葉を結びつけやすい色設計です。"
            ),
            "spatial_composition": (
                f"{size}と{pattern}の組み合わせにより、面の細かさと広がり方を調整しやすく、"
                f"{space_type}の見え方を補正しやすい構成です。"
            ),
            "material_characteristics": (
                f"{material}は意匠性と実用性の説明がしやすく、"
                "現場での説得材料として扱いやすい素材です。"
            ),
            "relationship_with_light": (
                f"{color}と{material}の表情は照明や自然光の当たり方で印象差が出るため、"
                "実サンプル確認との相性が良い提案です。"
            ),
            "trend_alignment": (
                f"{desired}を軸にしつつ、過度に流行へ寄りすぎないため、"
                f"{title}の提案として長く受け入れられやすい方向です。"
            ),
        },
        "strengths": strengths,
        "weaknesses": weaknesses,
        "improvements": improvements,
    }
