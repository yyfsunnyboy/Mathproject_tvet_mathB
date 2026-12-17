"""Two additional U8 scaffolds pinned to independent lesson examples."""
import random

from core.domain.promoted.univariate_statistics.univariate_statistics_domain import (
    percentile_frequency, unknown_given_sd,
)

PROJECTIONS = {
    "src_12920_affine_percentile": ("gh_MedianAndPercentiles",12920,"percentile_frequency"),
    "src_12925_inverse_sd": ("gh_VarianceAndStandardDeviation",12925,"unknown_given_sd"),
}


def generate_projection(component, seed=None):
    skill,src,operation=PROJECTIONS[component]
    rng=random.Random(seed)
    if component.endswith("_affine_percentile"):
        data=sorted(rng.sample(range(8,55),10))
        k,b=rng.choice((2,3,4)),rng.randrange(2,11)
        p=40
        old=percentile_frequency(values=data,counts=[1]*len(data),percentiles=[p])["parts"][0]["value"]
        transformed=[k*x+b for x in data]
        adjusted=percentile_frequency(values=transformed,counts=[1]*len(data),percentiles=[p])["parts"][0]["value"]
        stem=(f"有一組由小到大排列的數據：{'、'.join(map(str,data))}。"
              f"每筆資料用 y={k}x+{b} 轉換。先求原資料的第 {p} 百分位數，再求新資料的第 {p} 百分位數。")
        labels=("原資料的第 40 百分位數","新資料的第 40 百分位數")
        values=(old,adjusted)
        detail=(f"共有 10 筆，40%×10=4，取原資料第 4、5 筆平均得到 {old}。"
                f"正倍率保持順序，新資料相同位置的平均為 {k}×({old})+{b}={adjusted}。")
    else:
        i,j,x,h,sd=rng.choice(((1,2,18,24,10),(2,4,8,11,4),(3,4,6,12,4),(2,3,4,6,2)))
        scale, offset=rng.randint(1,3),rng.randint(2,18)
        fixed=[offset,offset+scale*i,offset+scale*j,offset+scale*h]
        given_sd=scale*sd
        observed=unknown_given_sd(prefix=fixed[:3],suffix=fixed[3:],sd=given_sd)["parts"][0]["value"]
        known=sum(fixed)
        squares=sum(v*v for v in fixed)
        lo,hi=fixed[2:]
        stem=(f"由小到大嚴格排列的五筆資料是 {fixed[0]}、{fixed[1]}、{lo}、x、{hi}，"
              f"母體標準差為 {given_sd}。先求四個已知數的和，再用「變異數＝平方的平均－平均的平方」求 x。")
        labels=("四個已知數的和","未知值 x")
        values=(known,observed)
        detail=(f"四個已知數的和為 {known}，平方和為 {squares}。"
                f"代入 ({squares}+x²)/5−[({known}+x)/5]²={given_sd}² 解方程，"
                f"並用 {lo}<x<{hi} 排除不合者，得到 x={observed}。")
    expected={f"part_{i}":str(v) for i,v in enumerate(values,1)}
    parts=[{"key":key,"label":label,"answer_type":"rational","checker":"rational_checker",
            "checker_key":"rational_checker","expected_answer":expected[key]}
           for key,label in zip(expected,labels,strict=True)]
    return {"skill_id":skill,"component_id":component,"textbook_example_id":src,"seed":seed,
            "problem_type_id":operation,"domain_operation":operation,
            "question_text":stem,"answer":expected,"correct_answer":expected,
            "answer_type":"multi_part","presentation_mode":"multiple_inputs","checker":"multi_part_answer_checker",
            "answer_contract":{"answer_type":"multi_part","checker":"multi_part_answer_checker",
                               "checker_key":"multi_part_answer_checker","parts":parts},
            "explanation":detail}
