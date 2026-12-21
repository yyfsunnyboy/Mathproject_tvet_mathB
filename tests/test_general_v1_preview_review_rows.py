import subprocess
from pathlib import Path
from core.general_v1_import_status import GeneralV1ImportStatus, GeneralV1StatusQueue


def _result(preview, explicit, rows):
    status = GeneralV1ImportStatus("qa")
    q = GeneralV1StatusQueue(status)
    status.start([("unit.docx", "unit.pdf")])
    status.begin_pair("unit", 1)
    if preview:
        q.put("INFO: [GENERAL PREVIEW] mode=enabled")
    q.put("INFO: [STAGE1 GATE] status=NEEDS_REVIEW rows=55 blocked=0 needs_review=1 reasons={'low_import_confidence': 1}")
    status.finish_pair("unit", {
        "status": "needs_review", "dry_run": explicit,
        "stage1_gate": {"needs_review": rows},
    })
    status.finish()
    return status.snapshot()["result"]


def test_general_v1_preview_carries_only_bounded_book_labels_and_review_codes():
    row = {"label":"隨堂練習１６", "reasons":["low_import_confidence", "needs_review_flag",
           "low_import_confidence", "RAW"], "id":112233, "stem":"PRIVATE-STEM"}
    items = [{"label":"<script>PRIVATE-LABEL</script>", "reasons":["low_import_confidence"]},
             *[row] * 15]
    result = _result(True, True, items)
    assert result["stage1_gate"]["needs_review"] == 1
    assert result["stage1_gate"]["status"] == "NEEDS_REVIEW"
    assert not result["stage1_ready"]
    rows = result["stage1_review_rows"]
    assert rows == [{"label":"隨堂練習16", "reasons":["low_import_confidence", "needs_review_flag"]}] * 12
    assert "PRIVATE" not in str(result) and "112233" not in str(result)
    assert "stage1_review_rows" not in _result(False, True, items)
    assert "stage1_review_rows" not in _result(True, False, items)


def test_preview_banner_uses_bounded_escaped_row_list_only():
    template = (Path(__file__).resolve().parents[1]/"templates/textbook_importer_v3.html").read_text(encoding="utf8")
    span = template[template.index("function previewStage1ReviewList("):template.index("function applyGeneralStatus(")]
    js = '''
const assert = require('node:assert/strict');
const escapeHtml = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const banner = {};
const EMPTY_DISPLAY = '-';
const document = {getElementById: () => banner};
''' + span + '''
const result = { dry_run:true, stage1_gate:{status:'NEEDS_REVIEW'},
    stage1_review_rows:[{label:'<hidden>', reasons:['<code>']}] };
renderGeneralStatusBanner({state:'completed', result});
assert.match(banner.innerHTML, /&lt;hidden&gt;/);
assert.match(banner.innerHTML, /&lt;code&gt;/);
assert.doesNotMatch(banner.innerHTML, /<hidden>|<code>/);
result.dry_run = false;
renderGeneralStatusBanner({state:'completed', result});
assert.doesNotMatch(banner.innerHTML, /hidden/);
'''
    subprocess.run(["node", "-"], input=js.encode("utf8"), check=True, capture_output=True)
