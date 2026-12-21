"""Explicit, local-only binding for an independently approved Stage 1 export.

Nothing imports this from app/catalog. Never supplies official IDs from the manifest;
they must come from a complete hash-pinned review snapshot.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

from core.practice_student_payload import student_question_payload
from . import source_contracts as formulas

COVERAGE = json.loads((Path(__file__).resolve().parents[2] /
                       "configs/general_high_math3a_u04_candidate_coverage.json").read_text(encoding="utf8"))
MAX_SNAPSHOT_BYTES = 2 * 1024 * 1024
MAX_IMAGE_BYTES = 16 * 1024 * 1024


def _digest(raw):
    return sha256(raw).hexdigest()


def _read_checked(path,expected,limit):
    if not isinstance(expected,str) or not re.fullmatch(r"[0-9a-f]{64}",expected):
        raise ValueError("reviewed SHA-256 is mandatory")
    with path.open("rb") as handle:
        raw=handle.read(limit+1)
    if len(raw)>limit or _digest(raw)!=expected:
        raise ValueError("reviewed file contents changed")
    return raw


class ReviewedBinding:
    def __init__(self,snapshot,*,expected_sha256):
        snapshot=Path(snapshot).resolve(strict=True)
        raw=_read_checked(snapshot,expected_sha256,MAX_SNAPSHOT_BYTES)
        obj=json.loads(raw)
        scope=("curriculum","volume","chapter")
        if any(obj.get(k)!=COVERAGE[k] for k in scope):
            raise ValueError("U04 scope mismatch")
        if "publisher" in obj and obj["publisher"]!=COVERAGE["publisher"]:
            raise ValueError("U04 publisher mismatch")
        if any((obj.get("source") or {}).get(k)!=v for k,v in COVERAGE["source"].items()):
            raise ValueError("U04 original Word/PDF changed")
        in_scope=obj.get("rows")
        if not isinstance(in_scope,list) or len(in_scope)!=len(formulas.ORDER):
            raise ValueError("U04 requires all 28 reviewed positions")
        by_label={}
        seen_ids=set()
        seen_anchors=set()
        for row in in_scope:
            if not isinstance(row,dict):
                raise ValueError("U04 malformed source row")
            sid=row.get("id")
            anchor=row.get("anchor_id")
            label=row.get("source_label")
            if (type(sid) is not int or sid<=0 or not isinstance(anchor,str) or not anchor.strip()
                    or not isinstance(label,str) or not label.strip()
                    or sid in seen_ids or anchor in seen_anchors or label in by_label):
                raise ValueError("U04 duplicate or invalid source identity")
            by_label[label]=row
            seen_ids.add(sid)
            seen_anchors.add(anchor)
        if set(by_label)!={pin["label"] for pin in COVERAGE["sources"].values()}:
            raise ValueError("U04 label coverage changed")

        private_rows={}
        private_images={}
        seen_image_hashes=set()
        for key in formulas.ORDER:
            pin=COVERAGE["sources"][key]
            row=by_label[pin["label"]]
            if (
                row.get("problem_type")!=pin["source_type"]
                or row.get("skill_id")!=pin["skill_id"]
                or row.get("linked_example")!=pin["linked_example"]
                or type(row.get("source_order")) is not int
                or row["source_order"]!=pin["source_order"]
                or not str(row.get("source_description","")).startswith(
                        f"{pin['label']} [source_type={pin['source_type']} | ")
                or not isinstance(row.get("problem_text"),str)
                or not row["problem_text"].strip()
            ):
                raise ValueError(f"U04 source owner/order/type/link changed: {key}")
            images=row.get("images")
            if not isinstance(images,list) or len(images)!=pin["required_figure_count"]:
                raise ValueError(f"U04 figure count changed: {key}")
            bound={k:row[k] for k in ("id","source_label","skill_id","source_order","anchor_id","problem_text",
                                      "source_description","problem_type")}
            bound["local_key"]=key
            if images:
                image=images[0]
                name=image.get("file")
                digest=image.get("sha256")
                if (not isinstance(name,str) or Path(name).name!=name or "/" in name or "\\" in name
                        or not name.lower().endswith(".png") or digest in seen_image_hashes):
                    raise ValueError(f"U04 invalid figure binding: {key}")
                image_path=(snapshot.parent/name).resolve(strict=True)
                if not image_path.is_relative_to(snapshot.parent):
                    raise ValueError("U04 reviewed figure outside its snapshot directory")
                png=_read_checked(image_path,digest,MAX_IMAGE_BYTES)
                if not png.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("U04 reviewed figure must be PNG")
                bound["figure_sha256"]=digest
                # Capture bytes only after hash verification so later builds cannot race a file mutation.
                private_images[key]=png
                seen_image_hashes.add(digest)
            private_rows[key]=MappingProxyType(bound)
        self._rows=MappingProxyType(private_rows)
        self._images=MappingProxyType(private_images)

    def db_identity(self):
        """Read-only copy of actual snapshot source fields for isolated scope checks."""
        return {row["id"]: {name:row[name] for name in
                ("skill_id","problem_text","source_description","problem_type","anchor_id","source_order")}
                for row in self._rows.values()}

    def label_keys_by_id(self):
        return {row["id"]:key for key,row in self._rows.items()}

    def denominator(self,skill):
        stages=COVERAGE["skills"][skill]
        return {stage:len(families) for stage,families in stages.items()}

    def stage_sources(self,skill,stage):
        return {fam:tuple(self._rows[key]["id"] for key in keys)
                for fam,keys in COVERAGE["skills"][skill][stage].items()}

    def _load_figure(self,key,digest):
        if self._rows[key].get("figure_sha256")!=digest:
            raise ValueError("U04 fixture image hash changed")
        return self._images[key]

    def build_local(self,key,seed):
        row=self._rows[key]
        q=formulas.build(key,seed,reviewed_source=row,figure_loader=self._load_figure)
        q.update(textbook_example_id=row["id"], component_id=f"src_{row['id']}",
                 problem_type_id=COVERAGE["sources"][key]["operation"])
        return _native_fields(q,key)

    def chapter(self,seeds):
        if len(seeds)!=len(formulas.WORKSHEET):
            raise ValueError("U04 requires one seed per configured textbook position")
        return [self.build_local(key,seed) for key,seed in zip(formulas.WORKSHEET,seeds,strict=True)]

    def regenerate_chapter_item(self,previous,index,seed):
        if (len(previous)!=len(formulas.WORKSHEET) or type(index) is not int
                or not 0<=index<len(formulas.WORKSHEET)):
            raise ValueError("U04 invalid chapter position")
        if any(q.get("textbook_example_id")!=self._rows[key]["id"]
               for q,key in zip(previous,formulas.WORKSHEET,strict=True)):
            raise ValueError("U04 chapter source positions changed")
        out=list(previous)
        out[index]=self.build_local(formulas.WORKSHEET[index],seed)
        return out


def _native_fields(q,key):
    contract=q["answer_contract"]
    parts=contract["parts"]
    first=parts[0]
    if len(parts)==1 and first["checker"] in {"single_choice","multi_choice"}:
        contract.update(answer_type=first["checker"],choices=first["choices"])
        q["choices"]=first["choices"]
    elif key in {"ex7","pr7"}:
        # A native SELECT cannot typeset LaTeX inside option rows. Use equivalent plain math.
        first["input_type"]="select"
        labels={
            "ex7":("200 sin x","200 cos x","100(sin x + cos x)","200(sin x + cos x)"),
            "pr7":("2(sin x + cos x)","2√3(sin x + cos x)","2 sin x + 2√3 cos x","2√3 sin x + 2 cos x"),
        }
        first["choices"]=[dict(c,text=f"({c['label']}) {txt}") for c,txt in zip(first["choices"],labels[key],strict=True)]
    if "image_base64" in q:
        q["requires_handwriting"]=True
        q["visual_spec"]={"kind":"image","placement":q["figure_placement"],
                          "usage":"practice_scratchpad_background","handwriting_allowed":True}
    return q


def student_view(q):
    """Read-only test view; never forwards answers, solutions or tutor internals before submit."""
    public=student_question_payload(q)
    public.update({key:q[key] for key in ("chapter_position","chapter_total","records_skill_mastery","shows_total_score")
                   if key in q})
    if len(q["answer_contract"]["parts"])>1 or q["answer_contract"]["parts"][0]["checker"] not in {"single_choice","multi_choice"}:
        public["keyboard_groups"]=list(q["keyboard_groups"])
    return public
