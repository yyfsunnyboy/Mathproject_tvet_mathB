"""The B2 tower problem serves its own diagram without leaking lengths."""
from importlib import import_module
from xml.etree import ElementTree

from test_b2_book_staged_practice import student_app  # shared isolated client


def test_student_tower_diagram_is_servable_and_matches_stem(student_app):
    _, client, _ = student_app
    sid = "vh_數學B2_SubSection_2_2_5"
    question = client.get("/get_next_question", query_string={
        "skill": sid, "component_id": "src_11695", "gen_seed": 7,
    }).get_json()
    assert question["component_id"] == "src_11695"
    assert "AC 沿河岸，AB 垂直河岸" in question["question_text"]
    assert "A、C 位於同岸，B 位於對岸" in question["question_text"]
    spec = question["visual_spec"]
    assert spec["kind"] == "image" and spec["usage"] == "practice_scratchpad_background"
    response = client.get(spec["asset_path"])
    assert response.status_code == 200 and response.mimetype == "image/svg+xml"
    svg = ElementTree.fromstring(response.data)
    namespace = "{http://www.w3.org/2000/svg}"
    assert {node.text for node in svg.iter(f"{namespace}text")} >= {"A", "B", "C", "D"}
    assert "非按比例" in svg.find(f"{namespace}title").text
    assert "AB 垂直河岸 AC" in svg.find(f"{namespace}desc").text
    # The new reference does not replace the established numerical checker.
    solution = {"AC": "200", "BC": "200sqrt(3)", "AB": "200sqrt(2)"}
    checked = client.post("/check_answer", json={
        "skill_id": sid, "question_uid": question["question_uid"],
        "problem_type_id": question["problem_type_id"], "answer": solution,
    })
    assert checked.status_code == 200 and checked.get_json()["correct"]
    oracle = import_module("skills." + sid).generate(component_id="src_11695", seed=7)
    assert oracle["correct_answer"]["AC"] == "200"


def test_tangent_illustrations_only_show_givens_not_answers():
    skill = import_module("skills.vh_數學B2_SubSection_4_2_3")
    for eid in (11859, 11860, 11871, 11885):
        q = skill.generate(component_id=f"src_{eid}", seed=7)
        assert not q["visual_spec"]["lines"]
        assert {point["label"] for point in q["visual_spec"]["points"]} == {"O", "P"}
    for eid in (11861, 11862, 11872):
        q = skill.generate(component_id=f"src_{eid}", seed=7)
        lines = q["visual_spec"]["lines"]
        assert len(lines) == 1 and lines[0]["label"] == "已知直線"
        g = q["metadata"]["givens"]
        assert (lines[0]["A"], lines[0]["B"], lines[0]["C"]) == (
            float(g["a"]), float(g["b"]), float(g["c_ref"]),
        )
