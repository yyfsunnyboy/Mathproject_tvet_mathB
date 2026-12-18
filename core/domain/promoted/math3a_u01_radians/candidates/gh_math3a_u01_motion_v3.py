"""Source-scoped review payload for two radian-motion components, not published."""

import base64
from io import BytesIO
from math import cos, radians, sin

from PIL import Image, ImageDraw
from sympy import latex

from .gh_math3a_u01_motion import motion_variant
from .gh_math3a_u01_sector_guides import reference_steps
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload


OPS = {2101368: "rolling_first_ground_contact", 2101361: "ferris_wheel_position"}


def _plot(number, data):
    image = Image.new("RGB", (620, 280), "white")
    draw = ImageDraw.Draw(image)
    r = 81
    base_y = 213 if number == 2101368 else 224

    def point(x0, y0, angle, distance=r):
        t = radians(angle)
        return x0 + distance * cos(t), y0 - distance * sin(t)

    def circle(x, y):
        draw.ellipse((x-r,y-r,x+r,y+r), outline="#263753", width=4)

    def mark(x, y, angle, name):
        u, v = point(x, y, angle)
        draw.line((x,y,u,v), fill="#356db6", width=3)
        draw.ellipse((u-4,v-4,u+4,v+4), fill="#263753")
        lx, ly = point(x, y, angle, r + 17)
        draw.text((lx,ly), name, fill="#17263b", anchor="mm")

    draw.line((26,base_y,594,base_y), fill="#3c4753", width=3)
    if number == 2101368:
        yc = base_y-r
        for cx, parts in ((151,((data["initial_A_degrees"],"A"),(data["initial_B_degrees"],"B"))),
                          (470,((data["final_A_degrees"],"A"),(270,"B")))):
            circle(cx,yc)
            for angle, name in parts:
                mark(cx,yc,angle,name)
        draw.line((255,139,358,139), fill="#263753", width=3)
        draw.polygon(((358,139),(346,132),(346,146)), fill="#263753")
    else:
        cx, yc = 310, base_y - r - 15
        circle(cx,yc)
        for a in range(0,360,30):
            u,v=point(cx,yc,a)
            draw.line((cx,yc,u,v),fill="#98a9bb",width=2)
            draw.ellipse((u-5,v-5,u+5,v+5),fill="#4a81cf")
        mark(cx,yc,270,"A")
        draw.text((cx+9,yc-7),"O",fill="#17263b")
        draw.arc((cx-r-10,yc-r-10,cx+r+10,yc+r+10), 275,335,fill="#263753",width=2)
        head=point(cx,yc,85,r+9)
        draw.polygon((head,(head[0]+10,head[1]+2),(head[0]+6,head[1]-7)),fill="#263753")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def generate_candidate(source_id, *, seed):
    candidate = motion_variant(source_id, seed=seed)
    g = candidate.givens
    if source_id == 2101368:
        stem = (f"如圖，半徑為 {g['radius_cm']} 公分的輪子，以 A 點接地並向右滾動。"
                rf"從 A 沿圓周順時針到 B 的圓心角是 \({g['angle_A_to_B_clockwise']}^\circ\)。"
                "到 B 第一次接地時，輪子前進多少公分？四捨五入到整數位。")
        steps = ["向右滾動時輪子順時針轉。B 要轉到最低點，轉過的是整圈減去圖上從 A 到 B 的小角。",
                 "把轉角換成弳，再用行程等於半徑乘弧度，最後四捨五入。"]
    else:
        stem = (f"摩天輪中心高 {g['center_height_m']} 公尺，直徑 {g['diameter_m']} 公尺，"
                f"逆時針轉一圈需 {g['period_min']} 分鐘。甲車廂由最低處開始，轉了 {g['elapsed_min']} 分鐘。\n"
                "(1) 車廂繞圓心轉多少弳？\n(2) 車廂繞行多少公尺？\n(3) 車廂離地多少公尺？")
        steps = ["已轉時間除以一圈時間，乘上 2π 得轉角 θ。",
                 "半徑 r 是直徑的一半，弧長等於 rθ。車廂從最低處開始，離地高為中心高減 r cos θ。"]
    guide = reference_steps(source_id)
    values = {k: str(v) for k,v in candidate.answers.items()}
    if source_id == 2101368:
        values = values["distance_cm"]
    op = OPS[source_id]
    matrix = {"givens":{"question_text":stem}, "answer":{"value":values,"canonical_form":values},
              "visual_spec":{}, "distractors":[], "explanation_steps":steps + guide,
              "validation_facts":{"domain_operation":op}}
    q = convert_domain_matrix_to_question_payload(
        matrix, presentation_mode="short_answer" if source_id==2101368 else "multiple_inputs",
        answer_type="short_answer" if source_id==2101368 else "multi_part",
        problem_type_id=op, domain_operation=op,
        answer_schema_key="numeric_scalar" if source_id==2101368 else "multi_part_scalar",
        component_id=f"src_{source_id}", textbook_example_id=source_id,
    )
    labels = {"rotation_rad":"轉角（弳）", "distance_m":"行進距離（公尺）", "height_m":"離地高度（公尺）"}
    for part in q["answer_contract"].get("parts", ()):
        part["label"] = part["display_label"] = labels[part["key"]]
    q["image_base64"] = _plot(source_id, candidate.diagram)
    q["reference_solution"] = steps + [
        (labels.get(k, "行進距離（公分）") + rf"：\({latex(v)}\)")
        for k,v in candidate.answers.items()
    ] + guide
    return q
