"""Exercise the B4 expectation table in the actual student question route."""
from fractions import Fraction

from test_b4_staged_practice import _grade, _session, staged_app


def test_expectation_distribution_table_is_public_but_answers_are_not(staged_app):
    app, uid = staged_app
    client = _session(app, uid)
    skill = "vh_數學B4_MathematicalExpectationDefinition"
    response = client.get("/get_next_question", query_string={
        "skill": skill, "mode": "type_rotation", "level": 1, "gen_seed": 19,
        "problem_type": "expectation_from_distribution",
    })
    assert response.status_code == 200, response.get_data(as_text=True)
    question = response.get_json()
    assert question["problem_type_id"] == "expectation_from_distribution"
    assert "|" not in question["new_question_text"]
    assert "answer" not in question and "correct_answer" not in question
    assert not question["choices"]

    table = question["table_data"]
    assert table["interaction_mode"] == "readonly"
    assert table["blank_cells"] == []
    assert table["headers"][0] == "X" and table["rows"][0][0] == "P(X = x)"
    probabilities = list(map(Fraction, table["rows"][0][1:]))
    assert sum(probabilities) == 1
    html = table["html"]
    assert html.count('<table class="math-table-readonly"') == 1
    assert html.count('<th scope="col">') == len(table["headers"])
    assert html.count("<td>") == len(probabilities)
    assert r"\(P(X = x)\)" in html and r"\frac{" in html
    assert "<input" not in html
    expected = sum(int(x) * p for x, p in zip(table["headers"][1:], probabilities, strict=True))
    assert _grade(client, skill, question, str(expected + 1))["correct"] is False
    assert _grade(client, skill, question, str(expected))["correct"] is True
