from core.practice_student_payload import student_question_payload


PREFIX = "vh_數學B3_"


def groups(skill, answer, **fields):
    public = student_question_payload(
        {"skill_id": PREFIX + skill, "question_text": fields.pop("question_text", "")},
        keyboard_source={"answer": answer, **fields},
    )
    assert "answer" not in public and "correct_answer" not in public
    return public["keyboard_groups"]


def test_same_unit_can_change_palette_per_question():
    assert groups("SubSection_1_1_4", "41") == []
    assert "parameters" in groups("SubSection_1_1_4", "5*n-7")


def test_inequality_direction_and_coefficients_do_not_select_individual_keys():
    a = groups("SubSection_2_1_2", {"(1)": "x<=2026", "(2)": "x>-110"})
    b = groups("SubSection_2_1_2", {"(1)": "x>=99", "(2)": "x<3"})
    assert a == b
    assert {"relation", "coordinates"} <= set(a)
    assert all(g.isidentifier() for g in a)


def test_domain_family_keeps_both_angle_units_and_planning_operands_available():
    assert "angle" in groups("SubSection_4_2_1", "pi/6")
    assert "angle" in groups("SubSection_4_2_1", "30°")
    assert {"log", "coordinates", "interval"} <= set(
        groups("SubSection_4_4_1", {"(1)": "x=0", "(2)": "(-oo,oo)"})
    )
    assert {"relation", "coordinates"} <= set(groups("SubSection_3_3_3", "12"))


def test_choice_and_untrusted_keyboard_groups_never_supply_a_palette():
    payload = {"skill_id": PREFIX+"SubSection_4_2_1", "keyboard_groups": ["123-secret"]}
    result = student_question_payload(payload, keyboard_source={
        "presentation_mode": "single_choice", "correct_answer": "A", "answer": "B",
    })
    assert result["keyboard_groups"] == []
    assert "answer" not in result
