import json
import os
import re
import hashlib
import shutil
import subprocess
from copy import deepcopy
from typing import Any

from flask import current_app


TEMPORARY_QUESTION_ASSET_ROOT = "uploads/question_assets"
PRODUCTION_QUESTION_ASSET_ROOT = "static/question_assets"


def is_reviewed_b4_private_asset(filename: str) -> bool:
    """Match the dedicated B4 V3 static subdirectory, including on Windows."""
    from posixpath import normpath

    name = normpath(filename.replace(chr(92), "/")).strip("/").casefold()
    return name.startswith((
        "question_assets/vocational/longteng/數學b4/reviewed_v3/",
        "question_assets/vocational/longteng/math_b4/reviewed_v3/",
    ))



STRONG_IMAGE_KEYWORDS = [
    "如圖",
    "下圖",
    "上圖",
    "右圖",
    "左圖",
    "圖中",
    "如右圖",
    "如左圖",
    "如下圖",
    "如上圖",
    "附圖",
]

WEAK_IMAGE_KEYWORDS = [
    "樹狀圖",
    "表格",
    "圓環",
    "著色",
    "路線圖",
    "幾何圖",
    "坐標圖",
]

INFER_IMAGE_KEYWORDS = [
    "如圖",
    "下圖",
    "上圖",
    "右圖",
    "左圖",
    "圖中",
    "附圖",
    "棋盤式街道圖",
    "著色樣式",
    "著色",
    "圖形",
]

def question_needs_image(question_text: str, ai_has_image: bool = False) -> bool:
    text = str(question_text or "").strip()
    if not text:
        return False
    if any(k in text for k in STRONG_IMAGE_KEYWORDS):
        return True
    if any(k in text for k in WEAK_IMAGE_KEYWORDS):
        return True
    if ai_has_image and re.search(r"圖\s*\d+|圖[一二三四五六七八九十]|\bfig\.?\s*\d+", text, flags=re.IGNORECASE):
        return True
    if ai_has_image and "圖" in text:
        return True
    if "圖形如下" in text:
        return True
    return False


def detect_image_reason(question_text: str) -> str:
    text = str(question_text or "").strip()
    for k in STRONG_IMAGE_KEYWORDS + WEAK_IMAGE_KEYWORDS:
        if k in text:
            return f"contains {k}"
    return "contains image-related keyword"


def render_pdf_page_to_image(pdf_path, page_index, output_path, dpi=200):
    import fitz

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc = fitz.open(pdf_path)
    try:
        page = doc.load_page(int(page_index))
        zoom = float(dpi) / 72.0
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        pix.save(output_path)
    finally:
        doc.close()
    return output_path


def _slug_component(value: Any, default: str = "unknown") -> str:
    text = str(value or "").strip()
    if not text:
        return default
    text = text.replace("\\", "_").replace("/", "_")
    text = re.sub(r"\s+", "_", text)
    text = re.sub(r"[^0-9A-Za-z_\-\u4e00-\u9fff]", "", text)
    return text or default


def safe_slug(text: str, max_len: int = 80) -> str:
    s = str(text or "").strip()
    if not s:
        return "unknown"
    s = re.sub(r'[<>:"/\\|?*]', "", s)
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^0-9A-Za-z_\-\u4e00-\u9fff]", "", s)
    s = re.sub(r"_+", "_", s).strip("_")
    if not s:
        return "unknown"
    return s[:max_len]


def _chapter_id(chapter_title: str) -> str:
    m = re.search(r"(\d+)", str(chapter_title or ""))
    if m:
        return f"CH{m.group(1)}"
    return _slug_component(chapter_title, default="CHX")


def _section_id(section_title: str) -> str:
    m = re.search(r"(\d+\s*-\s*\d+)", str(section_title or ""))
    if m:
        return m.group(1).replace(" ", "")
    return _slug_component(section_title, default="section")


def _chapter_slug(chapter_title: str | None) -> str:
    t = str(chapter_title or "").strip()
    if not t:
        return "chapter_unknown"
    n = re.search(r"第?\s*(\d+)\s*章|^\s*(\d+)\b", t)
    num = None
    if n:
        num = n.group(1) or n.group(2)
    if num:
        name = re.sub(r"第?\s*\d+\s*章?", "", t).strip()
        slug_name = safe_slug(name) if name else "unknown"
        return f"ch{int(num):02d}_{slug_name}"
    return f"ch_unknown_{safe_slug(t)}"


def _section_slug(section_title: str | None) -> str:
    t = str(section_title or "").strip()
    if not t:
        return "section_unknown"
    m = re.search(r"(\d+\s*-\s*\d+)", t)
    if m:
        sec_no = m.group(1).replace(" ", "")
        rest = t.replace(m.group(1), "").strip()
        rest_slug = safe_slug(rest) if rest else "unknown"
        return f"sec_{sec_no}_{rest_slug}"
    return f"sec_unknown_{safe_slug(t)}"


def build_question_asset_dir(
    curriculum: str,
    publisher: str,
    volume: str,
    chapter_title: str | None,
    section_title: str | None,
    source_filename: str | None = None,
) -> str:
    _ = source_filename
    curriculum_slug = safe_slug(curriculum or "unknown")
    publisher_slug = safe_slug(publisher or "unknown")
    volume_slug = safe_slug(volume or "unknown")
    ch_slug = _chapter_slug(chapter_title)
    sec_slug = _section_slug(section_title)
    return os.path.join(
        *TEMPORARY_QUESTION_ASSET_ROOT.split("/"),
        curriculum_slug,
        publisher_slug,
        volume_slug,
        ch_slug,
        sec_slug,
    ).replace("\\", "/")


def build_production_question_asset_dir(
    curriculum: str,
    publisher: str,
    volume: str,
    chapter_title: str | None,
    section_title: str | None,
    source_filename: str | None = None,
) -> str:
    """Return the Git-deployable root for gated QUESTION_REQUIRED assets."""
    staging = build_question_asset_dir(
        curriculum,
        publisher,
        volume,
        chapter_title,
        section_title,
        source_filename,
    )
    suffix = staging.removeprefix(TEMPORARY_QUESTION_ASSET_ROOT).lstrip("/")
    return f"{PRODUCTION_QUESTION_ASSET_ROOT}/{suffix}".rstrip("/")


def build_question_assets_dir(curriculum_info, chapter_title, section_title):
    curriculum = curriculum_info.get("curriculum", "unknown")
    publisher = curriculum_info.get("publisher", "unknown")
    volume = curriculum_info.get("volume", "unknown")
    chapter_id = _chapter_id(chapter_title)
    section_id = _section_id(section_title)
    rel_dir = build_question_asset_dir(curriculum, publisher, volume, chapter_title, section_title)
    abs_dir = os.path.join(current_app.root_path, rel_dir)
    os.makedirs(abs_dir, exist_ok=True)
    return rel_dir, abs_dir, chapter_id, section_id


def build_question_code(chapter_id, section_id, kind, index):
    return f"{chapter_id}_{section_id}_{kind}_{index}"


def build_question_asset_filename(
    source_type: str,
    question_title: str,
    question_id_or_dedupe: str | None,
    fig_index: int,
    ext: str,
) -> str:
    st = safe_slug(source_type or "textbook_practice")
    qtitle = safe_slug(question_title or "untitled")
    qhash = safe_slug(question_id_or_dedupe or "unknown", max_len=16)[:8] or "unknown"
    ex = str(ext or "").lower().lstrip(".")
    ex = ex or "bin"
    return f"{st}_{qtitle}_{qhash}_fig{int(fig_index)}.{ex}"


def convert_vector_image_to_png(input_path, output_path) -> tuple[bool, str | None]:
    tools = [
        ("soffice", ["soffice", "--headless", "--convert-to", "png", "--outdir", os.path.dirname(output_path), input_path]),
        ("magick", ["magick", input_path, output_path]),
        ("inkscape", ["inkscape", input_path, "--export-type=png", f"--export-filename={output_path}"]),
    ]
    for cmd, argv in tools:
        if shutil.which(cmd) is None:
            continue
        try:
            subprocess.run(argv, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if cmd == "soffice":
                base = os.path.splitext(os.path.basename(input_path))[0] + ".png"
                produced = os.path.join(os.path.dirname(output_path), base)
                if os.path.exists(produced) and produced != output_path:
                    shutil.move(produced, output_path)
            if os.path.exists(output_path):
                return True, None
        except Exception as e:
            last = str(e)
    return False, locals().get("last", "no_converter_available")


def find_best_page_index(content_by_page, question_text):
    if not isinstance(content_by_page, dict):
        return None
    q = str(question_text or "").strip()
    if not q:
        return None
    lines = [ln.strip() for ln in q.splitlines() if ln.strip()]
    token = lines[0] if lines else q
    token = token[:40]
    for page_no, text in content_by_page.items():
        if token and token in str(text or ""):
            return int(page_no)
    return None


def make_page_image_asset(
    *,
    reason,
    rel_image_path,
    page_index,
):
    return {
        "asset_type": "page_image",
        "path": rel_image_path.replace("\\", "/"),
        "page_index": page_index,
        "source_page": None,
        "bbox": None,
        "needs_crop_review": True,
        "reason": reason,
        "image_description": "",
    }


def _extract_explicit_source_page(item: dict) -> int | None:
    source_page = item.get("source_page")
    if source_page is not None:
        try:
            return int(source_page)
        except Exception:
            return None
    page_index = item.get("page_index")
    if page_index is not None:
        try:
            return int(page_index) + 1
        except Exception:
            return None
    return None


def _to_page_map(extracted_pages: list | dict) -> dict[int, str]:
    page_map: dict[int, str] = {}
    if isinstance(extracted_pages, dict):
        for k, v in extracted_pages.items():
            try:
                page_map[int(k)] = str(v or "")
            except Exception:
                continue
        return page_map
    if isinstance(extracted_pages, list):
        for idx, text in enumerate(extracted_pages, start=1):
            page_map[idx] = str(text or "")
    return page_map


def infer_source_page_for_question(
    item: dict,
    extracted_pages: list,
    section_title: str | None = None,
    concept_name: str | None = None,
) -> tuple[int | None, str]:
    if not isinstance(item, dict):
        return None, "missing_source_page"

    explicit = _extract_explicit_source_page(item)
    if explicit is not None:
        return explicit, "explicit_source_page"

    page_map = _to_page_map(extracted_pages)
    if not page_map:
        return None, "missing_source_page"

    title = str(item.get("source_description") or item.get("practice_title") or item.get("example_title") or item.get("title") or "").strip()
    problem_text = str(item.get("problem_text") or item.get("problem") or item.get("question") or "").strip()
    image_description = str(item.get("image_description") or "").strip()

    snippets = []
    for source in (problem_text, title):
        if not source:
            continue
        for ln in re.split(r"[\n。；;]", source):
            s = ln.strip()
            if len(s) >= 6:
                snippets.append(s[:30])
        if source and len(source) >= 6:
            snippets.append(source[:40])
    for snip in snippets:
        for pno, ptxt in page_map.items():
            if snip and snip in ptxt:
                return pno, "matched_problem_text"

    if bool(item.get("has_image")) and image_description:
        for key in [image_description] + INFER_IMAGE_KEYWORDS:
            if not key:
                continue
            for pno, ptxt in page_map.items():
                if key in ptxt:
                    return pno, "matched_image_description"

    combined = f"{title}\n{problem_text}"
    if any(k in combined for k in INFER_IMAGE_KEYWORDS):
        for key in INFER_IMAGE_KEYWORDS:
            if key in combined:
                for pno, ptxt in page_map.items():
                    if key in ptxt:
                        return pno, "matched_image_keywords"

    neighbor_pages = item.get("_neighbor_source_pages")
    if isinstance(neighbor_pages, list):
        valid = []
        for x in neighbor_pages:
            try:
                valid.append(int(x))
            except Exception:
                continue
        if valid:
            return sorted(valid)[0], "neighbor_source_page"

    return None, "missing_source_page"


def attach_image_metadata(record, metadata):
    if not isinstance(metadata, dict):
        return False
    for field in ("metadata_json", "extra_json", "notes", "remarks"):
        if not hasattr(record, field):
            continue
        existing_raw = getattr(record, field, None)
        existing = {}
        if isinstance(existing_raw, str) and existing_raw.strip():
            try:
                existing = json.loads(existing_raw)
            except Exception:
                existing = {"raw": existing_raw}
        merged = dict(existing)
        merged.update(metadata)
        setattr(record, field, json.dumps(merged, ensure_ascii=False))
        return True
    return False


def parse_notes_dict(notes: Any) -> dict:
    """Safely parse TextbookExample.notes into a dict. Never raises."""
    if notes is None:
        return {}
    if isinstance(notes, dict):
        return dict(notes)
    if isinstance(notes, (bytes, bytearray)):
        try:
            notes = notes.decode("utf-8", errors="ignore")
        except Exception:
            return {}
    if not isinstance(notes, str):
        return {}
    text = notes.strip()
    if not text:
        return {}
    try:
        parsed = json.loads(text)
    except Exception:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def extract_raw_image_assets_from_notes(notes: Any) -> list[dict]:
    """Return notes.image_assets list or [] for any notes shape. Never raises."""
    meta = parse_notes_dict(notes)
    assets = meta.get("image_assets")
    if not isinstance(assets, list):
        return []
    return [a for a in assets if isinstance(a, dict)]


def normalize_question_asset_relpath(path: Any) -> str | None:
    """Normalize a stored question-asset path to a safe app-relative path."""
    raw = str(path or "").strip().replace("\\", "/")
    if not raw:
        return None
    raw = raw.lstrip("/")
    if raw.startswith("http://") or raw.startswith("https://"):
        return None
    if raw.startswith(f"{TEMPORARY_QUESTION_ASSET_ROOT}/"):
        return raw
    if raw.startswith(f"{PRODUCTION_QUESTION_ASSET_ROOT}/"):
        return raw
    if raw.startswith("question_assets/"):
        return "static/" + raw
    return None


def production_question_asset_relpath(path: Any) -> str | None:
    """Map a legacy staging reference to the production storage contract."""
    rel = normalize_question_asset_relpath(path)
    if not rel:
        return None
    if rel.startswith(f"{TEMPORARY_QUESTION_ASSET_ROOT}/"):
        suffix = rel.removeprefix(TEMPORARY_QUESTION_ASSET_ROOT).lstrip("/")
        return f"{PRODUCTION_QUESTION_ASSET_ROOT}/{suffix}"
    return rel


def normalize_production_question_asset_payload(payload: Any) -> dict[str, Any]:
    """Rewrite QUESTION_REQUIRED runtime image references to the static contract."""
    out = deepcopy(payload) if isinstance(payload, dict) else {}
    visual = out.get("visual_spec")
    if not isinstance(visual, dict) or visual.get("required") is not True:
        return out

    def convert(value: Any, *, public_url: bool = False) -> Any:
        rel = production_question_asset_relpath(value)
        if not rel:
            return value
        return f"/{rel}" if public_url else rel

    if visual.get("kind") == "image":
        visual["asset_path"] = convert(visual.get("asset_path"), public_url=True)
    aids = out.get("visual_aids")
    if isinstance(aids, list):
        for aid in aids:
            if isinstance(aid, dict) and aid.get("kind") == "image":
                aid["asset_path"] = convert(aid.get("asset_path"), public_url=True)
    metadata = out.get("metadata")
    if isinstance(metadata, dict) and metadata.get("source_visual_asset"):
        metadata["source_visual_asset"] = convert(metadata["source_visual_asset"])
    response_contract = out.get("visual_response_contract")
    if isinstance(response_contract, dict) and response_contract.get("reference_asset"):
        response_contract["reference_asset"] = convert(
            response_contract["reference_asset"]
        )
    return out


def question_asset_public_url(path: Any, *, root_path: str | None = None) -> str | None:
    """
    Build a browser URL for a question asset.

    Production assets use Flask's /static route. Legacy staging assets retain
    the existing /uploads/question_assets route.
    Returns None if path is invalid or the file is missing on disk.
    """
    rel = normalize_question_asset_relpath(path)
    if not rel:
        return None
    try:
        if root_path is None:
            try:
                root_path = current_app.root_path
            except Exception:
                root_path = os.getcwd()
        abs_path = os.path.normpath(os.path.join(root_path, rel.replace("/", os.sep)))
        root_norm = os.path.normpath(root_path)
        if not abs_path.startswith(root_norm):
            return None
        if not os.path.isfile(abs_path):
            return None
    except Exception:
        return None
    return "/" + rel


def list_student_image_assets_from_notes(
    notes: Any,
    *,
    root_path: str | None = None,
) -> list[dict[str, Any]]:
    """
    Convert notes.image_assets into student-displayable entries.

    Each item: {url, path, display_path}. Invalid/missing files are skipped.
    Assets marked needs_review / rejected are not student-ready (existence alone
    is not sufficient evidence of visual correctness).
    """
    from core.textbook_pdf_visual_acceptance import student_asset_is_accepted

    notes_dict: dict[str, Any] = {}
    if isinstance(notes, dict):
        notes_dict = notes
    elif isinstance(notes, str) and notes.strip():
        try:
            parsed = json.loads(notes)
            if isinstance(parsed, dict):
                notes_dict = parsed
        except Exception:
            notes_dict = {}

    out: list[dict[str, Any]] = []
    for asset in extract_raw_image_assets_from_notes(notes):
        try:
            if not student_asset_is_accepted(asset, notes=notes_dict):
                continue
            display = asset.get("display_path") or asset.get("path") or ""
            url = question_asset_public_url(display, root_path=root_path)
            if not url:
                # Staging notes may still point at uploads/; prefer production
                # static path when that file exists.
                prod = production_question_asset_relpath(display)
                if prod and prod != display:
                    url = question_asset_public_url(prod, root_path=root_path)
                    if url:
                        display = prod
            if not url:
                continue
            rel = normalize_question_asset_relpath(display) or ""
            out.append(
                {
                    "url": url,
                    "path": rel,
                    "display_path": rel,
                }
            )
        except Exception:
            continue
    return out
