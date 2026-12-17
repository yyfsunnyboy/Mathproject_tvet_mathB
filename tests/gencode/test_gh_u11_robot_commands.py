import re

from agent_skills_v3.gh_GeneralizedAngle.components.src_2101247.generate import generate
from core.checkers.multi_part_answer_checker import check_multi_part_answer
from core.domain.promoted.gh_math2_unit11_trigonometry import domain

OP = "robot_heading_and_two_movements"


def assert_commands(payload, x, y, heading):
    text = payload["question_text"]
    assert f"P({x},{y})" in text
    assert "sqrt" not in text and "*" not in text
    commands = re.findall(r"\((\d)\) \[(-?\d+)\u00b0,([^\]]+)\]", text)
    distance = f"{abs(x)}\u221a2"
    target = (str(heading), distance)
    expected = [(str(d), distance) for d in (45, 135, -45, -135) if d != heading]
    expected.append((str(heading), "-" + distance))
    answer = payload["correct_answer"]
    index = int(answer["part_1"])
    expected.insert(index - 1, target)
    assert commands == [(str(i), *cmd) for i, cmd in enumerate(expected, 1)]
    assert len(payload["answer_contract"]["parts"]) == 5
    return index


def test_textbook_robot_and_grading():
    payload = generate(seed=0)
    assert assert_commands(payload, -6, 6, 135) == 5
    assert "[60\u00b0,8]" in payload["question_text"]
    assert "[-120\u00b0,3]" in payload["question_text"]
    answer = payload["correct_answer"]
    assert answer == dict(part_1="5", part_2="4", part_3="4*sqrt(3)",
                          part_4="11/2", part_5="5*sqrt(3)/2")
    for choice in range(1, 6):
        result = check_multi_part_answer(
            dict(answer, part_1=str(choice)), answer,
            answer_contract=payload["answer_contract"],
        )
        assert result["is_correct"] == (choice == 5)


def test_robot_all_diagonals_and_positions():
    for k in range(2, 10):
        for x, y, angle in ((-k, k, 135), (k, k, 45), (-k, -k, -135), (k, -k, -45)):
            positions = set()
            for r in range(4, 9):
                model = domain.build(seed=0, domain_operation=OP, constraints={
                    "u11_source_givens": [x, y, 60, r, -120, 3],
                })
                payload = domain.adapt(model, domain_operation=OP)
                positions.add(assert_commands(payload, x, y, angle))
            assert positions == {1, 2, 3, 4, 5}
