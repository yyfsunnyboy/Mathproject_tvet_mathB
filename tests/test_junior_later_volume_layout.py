"""Scoped student-facing regression for the later junior book layout."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _node(script, *args):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js required")
    return json.loads(subprocess.run([node, "-e", script, *map(str, args)],
                                     check=True, capture_output=True, text=True,
                                     encoding="utf-8").stdout)


def test_reviewed_junior_writable_figure_keeps_scope_and_choice_panels():
    # First two books, other curricula, unmatched operations, and choice
    # galleries must retain the existing renderer.
    script = r"""
    const fs = require('fs');
    const html = fs.readFileSync(process.argv[1], 'utf8');
    const start = html.indexOf('        function isJuniorBook3WritableFigure(');
    const end = html.indexOf('        function renderJuniorBook3ChoiceGallery(', start);
    const check = new Function(html.slice(start, end) + '; return isJuniorBook3WritableFigure')();
    const base = {skill_id:'jh_\u6578\u5b782\u4e0a_Test', problem_type_id:'junior_kx_wb_2up_11_b05',
                  visual_spec:{kind:'image'},image_base64:'data:image/svg+xml;base64,AA=='};
    const result = [base,
       {...base,skill_id:'jh_\u6578\u5b781\u4e0a_Test'},
       {...base,skill_id:'jh_\u6578\u5b781\u4e0b_Test'},
       {...base,skill_id:'gh_Test'},
       {...base,problem_type_id:'junior_kx_wb_2up_11_other'},
       {...base,visual_spec:{kind:'image',choice_panels:true}},
       {...base,image_base64:''}].map(check);
    process.stdout.write(JSON.stringify(result));
    """
    assert _node(script, ROOT / "templates/index.html") == [True, False, False, False, False, False, False]


def test_background_top_alignment_is_opt_in_and_resets_between_questions():
    script = r"""
    const L = require(process.argv[1]);
    const draw = [];
    const ctx = {canvas:{clientWidth:350,clientHeight:500},clearRect(){},fillRect(){},save(){},restore(){},drawImage(img,x,y,w,h){draw.push({x,y,w,h})}};
    const image = {naturalWidth:640,naturalHeight:360};
    L.setCompactQuestionFigure(false);
    const first = L.setImagesBackground([image], ['specified.png'],ctx,350,500,{topAlign:true});
    const bounds1 = L.getLastRenderBounds();
    const next = L.setImagesBackground([image], ['other.png'],ctx,350,500);
    const bounds2 = L.getLastRenderBounds();
    L.resetQuestionBackground();
    process.stdout.write(JSON.stringify({first,next,bounds1,bounds2,reset:!L.hasQuestionBackground()}));
    """
    out = _node(script, ROOT / "static/js/scratchpad_layers.js")
    assert out["first"] and out["next"] and out["reset"]
    assert out["bounds1"]["minY"] < 40
    assert out["bounds2"]["minY"] > out["bounds1"]["minY"] + 70
    assert out["bounds1"]["width"] == out["bounds2"]["width"]
    assert out["bounds1"]["height"] == out["bounds2"]["height"]