"""Worked reference solutions for elective mathematics A upper unit 1."""
from __future__ import annotations

import re


METHODS = {
    "ex1": r"逐項列出數列的前幾項。分母含有 n 的正次方時，該項隨 n 增大而趨近 0；常數數列的每一項相同，極限就是該常數。",
    "pr1": r"分母含有 n 的正次方時，該項隨 n 增大而趨近 0。常數項保持不變；常數數列的每一項相同，極限就是該常數。",
    "pr2": r"若數列各項的絕對值隨 n 無限增大，數列發散。正負號交替且不靠近固定數的數列也發散。含有 \(\frac{1}{n}\) 的項趨近固定的數，該數列收斂。",
    "ex2": r"等比數列 \(\left\langle r^n\right\rangle\) 在 \(-1<r\le 1\) 時收斂。其中 \(-1<r<1\) 時極限為 0，\(r=1\) 時極限為 1。\(|r|>1\) 或 \(r=-1\) 時發散。",
    "pr3": r"等比數列 \(\left\langle r^n\right\rangle\) 在 \(-1<r\le 1\) 時收斂。先計算底數的絕對值，再與 1 比較。\(-1<r<1\) 時極限為 0。",
    "ex3": r"含有 \(\frac{1}{n}\) 或 \(\frac{1}{n^2}\) 的項趨近 0。利用極限的加法、減法與乘法，分別求出各部分的極限再運算。",
    "pr4": r"含有 \(\frac{1}{n}\)、\(\frac{1}{n^2}\) 或分母隨 n 增大的分式趨近 0。利用極限的四則運算，將各部分的極限代入。",
    "ex4": r"有理式將分子與分母同除以最高次的 n 的乘方。分子次數低於分母時極限為 0；次數相同時取最高次項係數的比。指數式將分子與分母同除以底數絕對值最大的指數項。",
    "pr5": r"有理式比較分子與分母的次數：次數相同時取最高次項係數的比，分子次數較低時極限為 0。指數式將分子與分母同除以底數最大的指數項。",
    "ex5": r"兩個分式各自發散，不能直接分開取極限。先通分合併成一個分式，再將分子與分母同除以最高次的 n 的乘方。",
    "pr6": r"兩個分式各自發散，不能直接分開取極限。先通分合併成一個分式，再將分子與分母同除以最高次的 n 的乘方。",
    "basic4": r"兩個分式各自發散，不能直接分開取極限。先通分合併成一個分式，再將分子與分母同除以最高次的 n 的乘方。",
    "ex6": r"利用平方和公式 \(1^2+2^2+\cdots+n^2=\frac{n(n+1)(2n+1)}{6}\)，代入後將分子與分母同除以 \(n^3\)。",
    "pr7": r"利用等差級數和 \(1+2+\cdots+n=\frac{n(n+1)}{2}\)，代入後比較分子與分母的最高次項。",
    "adv9": r"第 (1) 小題利用 \(1+2+\cdots+n=\frac{n(n+1)}{2}\)。第 (2) 小題利用等比級數和公式；分母的底數大於分子級數的公比，所以極限為 0。",
    "pr8": r"將 k 從下限依序代入到上限，寫出每一項，得到連加形式，再把各項相加。",
    "ex7": r"展開一般項 \(k(k+2)=k^2+2k\)，利用 \(\sum k^2=\frac{n(n+1)(2n+1)}{6}\) 與 \(\sum k=\frac{n(n+1)}{2}\)。",
    "pr9": r"展開一般項 \(\frac{k(k+1)}{2}=\frac{k^2+k}{2}\)，利用平方和與等差和公式。",
    "pr10": r"將 n=1 代入求和記號的一般項，得到級數的第一項。無窮級數在一般項之後仍有無窮多項，選項必須保留後面的 \(\cdots\)。",
    "ex8": r"由相鄰兩項的比求出公比 r。\(|r|<1\) 時級數收斂，和為 \(\frac{a}{1-r}\)；\(|r|\ge 1\) 時級數發散，和不存在。",
    "pr11": r"由相鄰兩項的比求出公比 r。\(|r|<1\) 時級數收斂，和為 \(\frac{a}{1-r}\)；\(|r|\ge 1\) 時級數發散，和不存在。",
    "basic5": r"由相鄰兩項的比求出公比 r。\(|r|<1\) 時級數收斂，和為 \(\frac{a}{1-r}\)；\(|r|\ge 1\) 時級數發散，和不存在。",
    "ex9": r"把循環小數寫成無窮等比級數。純循環小數的循環節除以同樣位數的 9；有不循環部分時，先分開不循環部分，再把循環部分寫成無窮等比級數。",
    "pr12": r"把循環小數寫成無窮等比級數。循環節有一位時分母用 9，有兩位時分母用 99；不循環的部分與整數部分另外相加。",
    "pr13": r"從第 1 次新增開始，每次新增的線段數是前一次的 2 倍，每條新線段的長度是前一次新線段的 \(\frac{1}{3}\)。第 k 次新增的線段長度總和為 \(\overline{AB}\left(\frac{2}{3}\right)^k\)。因此 \(S_n=\overline{AB}\sum_{k=0}^{n}\left(\frac{2}{3}\right)^k=3\overline{AB}\left(1-\left(\frac{2}{3}\right)^{n+1}\right)\)。",
    "ex11": r"由圖可知，下一層每個黑色三角形的面積是上一層每個黑色三角形面積的 \(\frac{1}{4}\)，下一層的個數是上一層的 2 倍。所以每一層黑色三角形面積的總和是上一層的 \(\frac{1}{2}\)，形成公比為 \(\frac{1}{2}\) 的無窮等比級數。",
    "pr14": r"圖(b) 中，連接正方形各邊中點所得的較小正方形，面積是原正方形的 \(\frac{1}{2}\)。最外層四個著色等腰直角三角形的面積合計為正方形 ABCD 面積的 \(\frac{1}{2}\)。著色區域每隔一層正方形出現一次，每向內兩層，正方形面積變為 \(\frac{1}{4}\)。因此著色面積為 \(\frac{A}{2}+\frac{A}{2}\cdot\frac{1}{4}+\frac{A}{2}\cdot\left(\frac{1}{4}\right)^2+\cdots=\frac{A/2}{1-1/4}=\frac{2A}{3}\)，其中 A 是正方形 ABCD 的面積。",
    "basic7": r"圖① 中間塗黑的三角形面積是原正三角形的 \(\frac{1}{4}\)。之後每一步把尚未塗色的三角形各分成四等份並塗黑中間一份，新增塗黑面積是當時未塗色面積的 \(\frac{1}{4}\)。未塗色面積每一步變為 \(\frac{3}{4}\)，所以 \(S_n=A\left(1-\left(\frac{3}{4}\right)^n\right)\)，其中 A 是原正三角形的面積。",
    "basic8": r"各週期的發行數量形成首項為第 1 個週期發行量、公比為 \(\frac{1}{2}\) 的無窮等比級數，總和為 \(\frac{a}{1-\frac{1}{2}}=2a\)。",
    "ex12": r"不等式左右兩側中，分母含有 n 的項都趨近 0，所以左右兩側的極限相同。由夾擠定理，\(c_n\) 的極限等於這個共同的極限。",
    "pr15": r"將不等式左右兩側的分子與分母同除以 n。含有 \(\frac{1}{n}\) 的項趨近 0，左右兩側得到相同的極限。由夾擠定理，\(c_n\) 的極限等於這個值。",
    "ex13": r"將已知不等式同除以右側的指數項，再同除以適當的 n 的乘方，得到 \(0\le\) 目標式 \(\le\) 一個含 \(\frac{1}{n}\) 的式子。兩側極限都是 0，由夾擠定理，目標式的極限為 0。",
    "pr16": r"由已知不等式，將各項同除以正數 n，得到 \(-\frac{1}{n}\le\) 目標式 \(\le\frac{1}{n}\)。兩側極限都是 0，由夾擠定理，極限為 0。",
    "pr17": r"\(\left(1+\frac{1}{n}\right)^n\) 隨 n 增大趨近 e。\(\left(1-\frac{1}{n}\right)^n\) 趨近 \(\frac{1}{e}\)，與 e 相差較大。在形式為 \(\left(1+\frac{1}{n}\right)^n\) 的選項中，n 較大者較接近 e。",
    "tf1": r"常數數列的每一項都相同，會趨近該常數，因此是收斂數列。敘述若稱它發散，就是錯的。",
    "tf2": r"分子有界，分母含有 n 的正次方並隨 n 增大，所以數列的極限為 0。比較敘述所說的極限與 0 是否相同。",
    "tf3": r"無窮等比級數的和公式 \(\frac{a}{1-r}\) 只在 \(|r|<1\) 時成立。當 \( |r|\ge 1 \) 且首項不為零時，通項不趨近於零，因此級數發散。\(|r|<1\) 時可以使用這個公式。",
    "basic1": r"分母隨 n 增大的項趨近 0。底數絕對值大於 1 的乘方，其絕對值無限增大，數列發散。底數絕對值小於 1 的乘方趨近 0。",
    "basic2": r"分母含有 n 的正次方的項趨近 0；底數絕對值小於 1 的乘方也趨近 0。利用極限的四則運算代入各部分的極限。",
    "basic3": r"有理式比較分子與分母的次數。指數式將分子與分母同除以底數最大的指數項，其餘比值的乘方趨近 0。",
    "basic6": r"第三項等於第一項乘以公比的平方，所以 \(r^2=\frac{\text{第三項}}{\text{第一項}}\)，公比有正、負兩個值。兩個公比的絕對值都小於 1，分別代入 \(S=\frac{a}{1-r}\)，得到兩個和。",
    "adv10": r"一般項 \(\frac{a^n-1}{b^n}=\left(\frac{a}{b}\right)^n-\left(\frac{1}{b}\right)^n\)。兩個部分都是無窮等比級數，分別用 \(\frac{\text{首項}}{1-\text{公比}}\) 求和後相減。",
    "adv11": r"設每次投擲獲勝的機率為 p，未獲勝的機率為 q=1-p。甲可以在第 1、3、5……次投擲獲勝，機率依序為 \(p,\ q^2p,\ q^4p,\ldots\)，總和為 \(\frac{p}{1-q^2}\)。",
    "adv12": r"若 \(b_n\) 有極限 L，對不等式取極限。左側加上的常數與右側的倍數共同限制 L，使上下界在同一個值相遇，由此得到 L。",
}

WORDS = {"收斂", "發散", "不存在", "○", "×"}
CHOICE_CHECKERS = {"choice", "single_choice", "multi_choice"}


def math(value, choice=False):
    value = str(value).strip()
    if value in WORDS or re.fullmatch(r"[0-9,\-]+", value) and "," in value:
        return value
    if choice and re.fullmatch(r"[1-4]", value):
        return f"({value})"
    if value.startswith(r"\(") and value.endswith(r"\)"):
        return value
    return rf"\({value}\)"


def answer_lines(parts):
    lines = []
    for item in parts:
        if item.get("solution_set"):
            if item["key"].endswith("_1"):
                values = " 或 ".join(math(value) for value in item.get("solution_values") or [])
                lines.append(f"兩個解：{values}")
            continue
        lines.append(f"{item['label']}：{math(item['answer'], item.get('checker') in CHOICE_CHECKERS)}")
    return lines


def build_reference(key, textbook_solution, parts, hints):
    lines = answer_lines(parts)
    answers = "\n".join(lines)
    textbook = str(textbook_solution or "").replace("\t", " ").strip()
    if textbook:
        body = textbook
    else:
        method = METHODS.get(key) or (hints[0] if hints else "")
        calculations = []
        for item in parts:
            if item.get("solution_set"):
                continue
            label = str(item["label"])
            if item.get("checker") in CHOICE_CHECKERS:
                calculations.append(f"{label}：{math(item['answer'], True)}")
            elif str(item["answer"]) in {"收斂", "發散", "○", "×"}:
                calculations.append(f"{label}：{item['answer']}")
            else:
                calculations.append(f"{label}的結果為 {math(item['answer'])}。")
        if key == "basic6":
            values = next((item.get("solution_values") for item in parts if item.get("solution_set")), [])
            calculations.append("兩個和分別為 " + " 與 ".join(math(value) for value in values) + "。")
        body = "解法：\n" + method
        if calculations:
            body += "\n" + "\n".join(calculations)
    return body + "\n\n參考答案：\n" + answers
