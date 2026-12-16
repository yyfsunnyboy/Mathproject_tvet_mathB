import json
import re

import pytest

from test_gh_math2_middle_isolated_chapters import student


def _read(client, unit, item):
    r = client.get("/chapter-self-practice", query_string={
        "volume": unit["volume"], "chapter": unit["unit"], "item": item,
    })
    assert r.status_code == 200
    return json.loads(re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);", r.get_data(as_text=True))[1])


def test_u6_coin_bits_and_urn_latex_on_isolated_chapter(student):
    from _practice_served_question import stored_question

    client, unit = student
    if unit["worksheet"][4]["example"] != 12854:
        pytest.skip("Unit 6 only")
    q = _read(client, unit, 5)
    expected = stored_question(q)["correct_answer"]
    correct = {k: "{" + ",".join(reversed(v)) + "}" for k, v in expected.items()}
    k = next(key for key, vals in expected.items() if any(x.startswith("0") for x in vals))
    bits = expected[k]
    extra = next((f"{i:0{len(bits[0])}b}" for i in range(2 ** len(bits[0])) if f"{i:0{len(bits[0])}b}" not in bits), "9" * len(bits[0]))
    wrong_sets = [bits[:-1], [*bits, extra], [*bits, bits[0]], [str(int(x,2)) for x in bits]]
    for values in wrong_sets:
        wrong = {**correct, k: "{" + ",".join(values) + "}"}
        a = client.post("/check_answer", json=dict(skill_id=q["skill_id"], question_uid=q["question_uid"], answer=wrong)).get_json()
        assert a["correct"] is False
    a = client.post("/check_answer", json=dict(skill_id=q["skill_id"], question_uid=q["question_uid"], answer=correct)).get_json()
    assert a["correct"] is True
    urn = _read(client, unit, 16)
    assert r"\frac" in urn["question_text"] and r"\text" not in urn["question_text"]
