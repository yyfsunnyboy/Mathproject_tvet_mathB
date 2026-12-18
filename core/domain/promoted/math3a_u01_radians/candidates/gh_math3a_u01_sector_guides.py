"""Optional pre-assessment drills for existing Math3A sector lesson references."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GuidedExample:
    stage: str
    target_source_ids: tuple[int, ...]
    title: str
    prompt: str
    check: str


GUIDES = {
    2101347: GuidedExample(
        "basic", (2101374, 2101376), "同一條弦，兩段不同的弧",
        r"半徑為 \(2\)，一條弦所對的小圓心角為 \(60^\circ\)。先寫出周長應使用的兩段邊界。",
        r"小弓形用小弧（\(60^\circ\)）＋弦；大弓形用大弧（\(300^\circ\)）＋同一條弦。"
        r"面積先用小扇形減三角形求小弓形；大弓形再用整圓減小弓形。",
    ),
    2101353: GuidedExample(
        "basic", (2101377,), "先找內外弧共用的角",
        r"環形扇形內半徑為 \(2\)、外半徑為 \(5\)，內弧長為 \(1\)。外弧長是多少？",
        r"先用內弧求共用圓心角 \(1/2\) 弳，再乘外半徑得到外弧長 \(5/2\)。"
        r"若要求周長，還要加兩段半徑差；若要求面積，外扇形減內扇形。",
    ),
    2101368: GuidedExample(
        "advanced", (2101361,), "走過的弧長不等於離地高度",
        r"摩天輪半徑為 \(r\)，輪心高 \(h\)，乘客從最低點起轉過 \(\theta\) 弳。"
        r"在 \(0,\ \pi/2,\ \pi\) 弳時，離地高度各是多少？",
        r"弧長是 \(r\theta\)；高度要看垂直投影 \(h-r\cos\theta\)，所以三個高度是 \(h-r,\ h,\ h+r\)。",
    ),
    2101369: GuidedExample(
        "advanced", (2101378,), "先標出哪個角真的在圓弧上",
        r"在 \(45^\circ\) 扇形內畫一個正方形：底邊在水平半徑上，左上角在斜半徑上，右上角在圓弧上。"
        r"若邊長為 \(s\)，右上角相對圓心的水平、垂直距離各是多少？",
        r"斜半徑傾角為 \(45^\circ\)，所以左上角向右、向上各 \(s\)；右上角再向右 \(s\)。"
        r"因此是 \(2s,\ s\)，由畢氏定理得到半徑 \(r=\sqrt{5}s\)。",
    ),
}


def reference_steps(source_id: int) -> list[str]:
    """Existing explanation/reference payload only; never stem, grader, or mastery."""
    guide = GUIDES.get(source_id)
    if guide is None:
        return []
    return [f"延伸小練習（不計掌握）｜{guide.title}：{guide.prompt}", f"自我檢查：{guide.check}"]
