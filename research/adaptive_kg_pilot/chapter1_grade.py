"""Use the existing runtime checkers for isolated adaptive Chapter 1 reuse."""
from core.gencode.answer_grading import grade_answer_for_current_question
from core.checkers.exact_multi_choice import exact_choice_set_matches

class _RedactedGradeLog:
    def info(self,*args,**kwargs):pass

_REDACTED_LOG=_RedactedGradeLog()

def grade_existing(answer,q,skill_id):
    if q.get("skill_id")!=skill_id:raise ValueError("skill identity mismatch")
    if q.get("problem_type_id")=="junior_kx_14_src24":
        # Same exact set predicate as /check_answer's reviewed 1-4 branch.
        # Request adapter is responsible for card_catalog/slot identity.
        if q.get("answer_type")!="multi_choice":raise ValueError("multiselect contract mismatch")
        labels={x["label"] for x in q["choices"]}
        if not isinstance(answer,list) or not answer or any(not isinstance(x,str) or x not in labels for x in answer) or len(set(answer))!=len(answer):
            return dict(correct=False,status="parse_error",invalid_input=True,result="請勾選至少一個有效選項。")
        correct=exact_choice_set_matches(answer,q.get("correct_answer"),q.get("choices"))
        return dict(correct=correct,status="correct" if correct else "incorrect",result="答對了！" if correct else "請再確認勾選的所有選項。")
    return grade_answer_for_current_question(answer,q,skill_id,log=_REDACTED_LOG)
