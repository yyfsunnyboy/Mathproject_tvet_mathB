"""Two reviewed vector proof originals, not scored by an objective checker."""
from base64 import b64encode

_SKILL = "gh_VectorDotProduct"
_IDS = (2101654, 2101669)

_REFERENCE = {
    2101654: [
        r"令 O 為半圓的圓心，半徑為 r。A、B 在直徑的兩端，所以 \(\overrightarrow{OB}=-\overrightarrow{OA}\)。",
        r"把 \(\overrightarrow{PA}\) 和 \(\overrightarrow{PB}\) 分別寫成 \(\overrightarrow{PO}+\overrightarrow{OA}\) 和 \(\overrightarrow{PO}-\overrightarrow{OA}\)。",
        r"兩向量的內積是 \(\lVert\overrightarrow{PO}\rVert^2-\lVert\overrightarrow{OA}\rVert^2=r^2-r^2=0\)。兩向量垂直，故 \(\angle APB=90^\circ\)。",
    ],
    2101669: [
        r"以 C 為共同起點，把 \(\overrightarrow{AB}\) 寫成 \(\overrightarrow{CB}-\overrightarrow{CA}\)。",
        r"因為 \(\angle C=90^\circ\)，所以 \(\overrightarrow{CB}\cdot\overrightarrow{CA}=0\)。",
        r"對 \(\overrightarrow{AB}\) 和自身取內積並展開，得 \(AB^2=BC^2+AC^2-2\overrightarrow{CB}\cdot\overrightarrow{CA}=BC^2+AC^2\)。",
    ],
}


def skill_for_original(sid):
    return _SKILL if sid in _IDS else None


def location_ids():
    return _IDS


def entry_for_original(row):
    from core.math3a_u09_candidate_runtime import manual_plot_pin
    from core.domain.promoted.math3a_u09_vector_operations.domain import _figure_loader,_resolve_source

    sid=getattr(row,"id",None)
    skill=skill_for_original(sid)
    if not skill or getattr(row,"skill_id",None)!=skill or not manual_plot_pin(sid):
        return None
    try:
        _,pin,_,assets=_resolve_source(sid)
        digests=pin["figure_sha256"]
        if sid==2101654 and len(digests)==1:
            raw=_figure_loader(pin,assets)(sid,0,digests[0])
            given="data:image/png;base64,"+b64encode(raw).decode("ascii")
        elif sid==2101669 and not digests:
            given=None
        else:
            return None
    except (OSError,ValueError,LookupError,TypeError):
        return None
    result={
        "mode":"ungraded","skill_id":skill,"label":pin["source_label"]+" 證明",
        "answer_input_type":"manual_drawing","u09_manual_original":True,
        "practice_scaffold":["請在手寫區寫出證明，再自行對照參考解法；這題不自動評分。"],
        "reference_solution":list(_REFERENCE[sid]),
    }
    if given:
        result.update(verified_figure_only=True,figure_media=[{"url":given,"alt":"教材半圓圖"}])
    return result
