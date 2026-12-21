"""Isolated U07 reviewed Stage 1 snapshot adapter; not a production source."""
from hashlib import sha256
import json
from pathlib import Path
from types import MappingProxyType

ROOT=Path(__file__).resolve().parents[1]
COVERAGE=json.loads((ROOT/"configs/general_high_math3a_u07_runtime_coverage.json").read_text(encoding="utf8"))
SNAPSHOT=ROOT/"instance/u07_verified_source/verified-stage1.json"


class ReviewedBinding:
    def __init__(self,snapshot,*,expected_sha256):
        path=Path(snapshot).resolve(strict=True)
        with path.open("rb") as handle:
            raw=handle.read(2_000_001)
        if len(raw)>2_000_000 or expected_sha256!=COVERAGE["snapshot_sha256"] or sha256(raw).hexdigest()!=expected_sha256:
            raise ValueError("U07 exact reviewed Stage 1 SHA required")
        obj=json.loads(raw)
        if any(obj.get(key)!=COVERAGE[key] for key in ("curriculum","volume","chapter","source")):
            raise ValueError("U07 source scope changed")
        rows=obj.get("rows")
        if not isinstance(rows,list) or len(rows)!=33 or {str(r["id"]) for r in rows}!=set(COVERAGE["sources"]):
            raise ValueError("U07 reviewed source rows changed")
        seen_anchors=set()
        loaded={}
        for row in rows:
            sid=row["id"]; pin=COVERAGE["sources"][str(sid)]
            if (type(sid) is not int or not row.get("problem_text") or not row.get("anchor_id")
                    or row["anchor_id"] in seen_anchors
                    or any(row.get(k)!=pin[k] for k in ("source_label","source_order","skill_id","linked_example"))
                    or len(row["images"])!=pin["asset_count"]):
                raise ValueError("U07 source label/owner/order/ancestry changed")
            seen_anchors.add(row["anchor_id"])
            for im in row["images"]:
                name=im["file"]
                image=(path.parent/name).resolve(strict=True)
                if Path(name).name!=name or not image.is_relative_to(path.parent):
                    raise ValueError("U07 figure outside reviewed fixture directory")
                with image.open("rb") as handle:
                    data=handle.read(16_777_217)
                if len(data)>16_777_216 or not data.startswith(b"\x89PNG\r\n\x1a\n") or sha256(data).hexdigest()!=im["sha256"]:
                    raise ValueError("U07 original figure bytes changed")
                loaded[(sid,im["sha256"])]=data
        self._rows=MappingProxyType({row["id"]:row for row in rows})
        self._images=MappingProxyType(loaded)

    def db_identity(self):
        return {sid:{k:row[k] for k in ("skill_id","source_description","problem_text","problem_type","anchor_id","source_order")}
                for sid,row in self._rows.items()}

    def label_keys_by_id(self):
        return {sid:str(sid) for sid in self._rows}

    def row(self,sid):
        return dict(self._rows[sid])

    def figure(self,sid,digest):
        return self._images[(sid,digest)]

    def build_local(self,key,seed):
        from agent_domains_candidate.math3a_u07_logarithmic_functions import source_contracts
        from core.domain.promoted.math3a_u07_logarithmic_functions.domain import build_local_source

        sid=int(key)
        row=self.row(sid)
        return build_local_source(row, COVERAGE["sources"][str(sid)], seed, builder=source_contracts, figure_loader=lambda _,digest:self.figure(sid,digest))


def grade_local(question,submitted):
    from core.domain.promoted.math3a_u07_logarithmic_functions.candidates import checkers

    rubric = dict(question, answer=question.get("correct_answer", question.get("answer")))
    return checkers.grade_details(rubric, submitted)
