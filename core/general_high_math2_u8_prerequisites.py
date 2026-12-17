"""Explicit, separate mean/affine prerequisites for Math2 Unit 8."""
from fractions import Fraction
import random

from core.domain.promoted.univariate_statistics.univariate_statistics_domain import weighted_mean_unknown, linear_mean_sd, linear_find_scale_sd

PROJECTIONS = {
    "src_12913_reverse_weighted": ("gh_Mean",12913,"weighted_mean_unknown"),
    "src_12942_scale_from_max": ("gh_DataScalingAndShifting",12942,"linear_find_scale_sd"),
    "src_12942_inverse_affine": ("gh_DataScalingAndShifting",12942,"linear_mean_sd"),
    "src_12942_negative_scale": ("gh_DataScalingAndShifting",12942,"linear_mean_sd"),
}


def generate_projection(component, seed=None):
    skill, src, operation = PROJECTIONS[component]
    rng=random.Random(seed)
    mean, sd = rng.randrange(20,55), rng.randrange(3,11)
    if component.endswith("_reverse_weighted"):
        x, y, z = (rng.randrange(50,90) for _ in range(3))
        known = Fraction(2*x+3*y+5*z,10)
        recovered = weighted_mean_unknown(values=[x,None,z],weights=[2,3,5],
                                          known_mean=str(known),unknown_index=1)["parts"][0]["value"]
        stem=(f"實作、報告、期末測驗分別占總成績 20%、30%、50%。實作 {x} 分、期末測驗 {z} 分，"
              f"總成績 {float(known):g} 分。先算已知兩項對總成績的貢獻，再求報告分數。")
        labels=("已知兩項的加權分數","報告分數")
        answers=(Fraction(2*x+5*z,10), recovered)
        explanation=f"已知貢獻是 {x}×20%＋{z}×50%＝{float(answers[0]):g}；用總成績減這個值，再除以報告權重 30%，得到 {recovered} 分。"
    elif component.endswith("_scale_from_max"):
        a,b = rng.choice((2,3,4)), rng.randrange(4,12)
        highest=mean+rng.randrange(6,16)
        new_mean,new_highest=a*mean+b,a*highest+b
        changed=linear_find_scale_sd(old_mean=mean,old_sd=sd,old_max=highest,
                                    new_mean=new_mean,new_max=new_highest)["parts"][0]["value"]
        stem=(f"某感測器的原讀值平均 {mean}、標準差 {sd}、最大值 {highest}。用 y=ax+b（a>0）校正後，"
              f"平均變成 {new_mean}、最大值變成 {new_highest}。先求倍率 a，再求校正後標準差。")
        labels=("倍率 a","校正後標準差")
        answers=(a,changed)
        explanation=f"因倍率為正，原最大值對應新最大值。比較『最大值減平均』可消去 b，倍率是 ({new_highest}−{new_mean})÷({highest}−{mean})＝{a}，新標準差為 {changed}。"
    elif component.endswith("_inverse_affine"):
        a,b = rng.choice((2,3,4)), rng.randrange(3,12)
        new_mean,new_sd=a*mean+b,a*sd
        answers=[v["value"] for v in linear_mean_sd(mean=new_mean,sd=new_sd,a=f"1/{a}",b=str(Fraction(-b,a)))["parts"]]
        stem=(f"某儀器將原讀值 x 轉成 y={a}x+{b}。轉換後的平均為 {new_mean}、標準差為 {new_sd}。"
              "求原讀值的平均與標準差。")
        labels=("原平均","原標準差")
        explanation=f"反向換算 x=(y−{b})÷{a}。平均先減 {b} 再除以 {a}，得 {answers[0]}；標準差只除以 {a}，得 {answers[1]}。"
    else:
        a,b = -rng.choice((2,3,4)), rng.randrange(3,12)
        answers=[v["value"] for v in linear_mean_sd(mean=mean,sd=sd,a=a,b=b)["parts"]]
        stem=f"某組數據 x 的平均為 {mean}、標準差為 {sd}。令新數據 y={a}x+{b}，求 y 的平均與標準差。"
        labels=("新平均","新標準差")
        explanation=f"平均用同一式換算，得 {answers[0]}。標準差量的是散開程度，乘以倍率的絕對值 {abs(a)}，平移不影響，故為 {answers[1]}。"
    expected={f"part_{i}":str(v) for i,v in enumerate(answers,1)}
    parts=[{"key":key,"label":label,"answer_type":"rational","checker":"rational_checker",
            "checker_key":"rational_checker","expected_answer":expected[key]}
           for key,label in zip(expected,labels,strict=True)]
    return {"skill_id":skill,"component_id":component,"textbook_example_id":src,"seed":seed,
            "problem_type_id":operation,"domain_operation":operation,
            "question_text":stem,"answer":expected,"correct_answer":expected,
            "answer_type":"multi_part","presentation_mode":"multiple_inputs","checker":"multi_part_answer_checker",
            "answer_contract":{"answer_type":"multi_part","checker":"multi_part_answer_checker",
                               "checker_key":"multi_part_answer_checker","parts":parts},
            "explanation":explanation}
