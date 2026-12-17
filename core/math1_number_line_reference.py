"""Exact Dragon Teng Math 1 U1 original #12277, optional self-check only.

Source: 單元01-實數.pdf, SHA256
6cba807f2223ad81c563173d72fcdceb4189e65f26b92a1d7210e15e8e642461,
PDF p5 / printed p6. Crops: Figure 3 (395,248,527,360) and the original
unmarked exercise number line (355,510,513,537), in PDF points.
"""
import base64
import hashlib
from pathlib import Path


_SKILL = "gh_RationalNumbers"
_STEM = "0fbc6765444535ab8451f39a0688b68c0b977ff1c4f9bb215ed5751624956b29"
_LABEL = "隨堂練習3 [source_type=in_class_practice | linked_example=例題2 | needs_review=true | dedupe=37a4a638c44c88ee]"
_ASSET = Path(__file__).resolve().parents[1] / "reports/gh_math1_verified_figures/unit1-draw-rational-points.png"
_ASSET_SHA = "3c72a2c76fd21832438de5dbdd2bf5b6daf45684c378241d2efd155d72cc0c32"


def math1_number_line_reference(row):
    if (getattr(row, "id", None), getattr(row, "skill_id", None),
            getattr(row, "source_curriculum", None), getattr(row, "source_volume", None),
            getattr(row, "source_chapter", None), getattr(row, "source_description", None)) != (
            12277, _SKILL, "general", "數學1", "單元1 實數", _LABEL):
        return None
    if hashlib.sha256((getattr(row, "problem_text", "") or "").encode("utf8")).hexdigest() != _STEM:
        return None
    try:
        image = _ASSET.read_bytes()
    except OSError:
        return None
    if not image.startswith(b"\x89PNG\r\n\x1a\n") or hashlib.sha256(image).hexdigest() != _ASSET_SHA:
        return None
    return {
        "mode": "ungraded",
        "label": "隨堂練習 3：在數線上標出有理數",
        "answer_input_type": "text",
        "verified_figure_only": True,
        "figure_media": [{"url": "data:image/png;base64," + base64.b64encode(image).decode("ascii")}],
        "practice_scaffold": ["手寫區上方是課本圖 3；請在下方空白數線標點。這題不自動評分。"],
        "reference_solution": [
            r"先仿圖 3 標正數：令數線上的 $P$ 為 3；從原點 $O$ 向斜上方作一射線，標出五段等長距離，第一點為 $A_1$，第五點為 $A_5$。",
            r"連結 $A_5P$，過 $A_1$ 作 $A_5P$ 的平行線，交數線於 $Q$。由相似三角形，$OQ:OP=1:5$，所以 $Q$ 在 $\frac{3}{5}$。",
            r"在 $O$ 左側取與 $Q$ 到原點等距的點，就是 $-\frac{3}{5}$。兩點分別落在 0 與 1、−1 與 0 之間，與 0 對稱。",
        ],
    }
