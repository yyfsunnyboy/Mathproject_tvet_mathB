
"""Regression of scoped B1 3-2 keyboard and post-grading reference steps."""
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]


def test_common_keyboard_preserves_other_skills_and_fixed_key_sizes():
    js=r"""
const {splitQuestionShortcuts}=require('./static/js/mathlive_input.js');
const assert=require('node:assert/strict');
for (const skill of ['RemainderTheorem','FactorTheorem']) {
  for (const groups of [null,[],['polynomial','coefficients','parameters','function']]) {
    const [head,extra]=splitQuestionShortcuts('vh_數學B1_'+skill,groups);
    assert.deepEqual(head.slice(0,6).map(i=>i.label),['f(','g(','a','b','k','x']);
    assert.equal(head[0].latex,'f(#0)');
    assert.equal(head[1].latex,'g(#0)');
    assert(head.length <= 8);
    assert.equal(head.length+extra.length,new Set([...head,...extra].map(i=>i.label)).size);
  }
}
for (const skill of ['gh_Series','vh_數學B1_PolynomialArithmetic','vh_數學B2_RemainderTheorem']) {
    assert(!splitQuestionShortcuts(skill,['function'])[0].some(i=>/^[fg]\($/.test(i.label)));
}
"""
    subprocess.run(["node","-e",js],cwd=ROOT,check=True)


def test_worked_steps_are_text_safe_and_never_visible_for_invalid_request():
    js=r"""
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const createElement=tag=>({tag,textContent:'',children:[],setAttribute(k,v){this[k]=v},appendChild(n){this.children.push(n)},style:{}});
let mathRuns=0;
const window={MathDisplayNormalizer:{typesetMathDisplay:async()=>{mathRuns++}}};
vm.runInNewContext(fs.readFileSync('./static/js/correct_answer_feedback.js','utf8'),{window,document:{createElement}});
const run=window.CorrectAnswerFeedback.render;
const worked_solution={kind:'b1_remainder_factor',table:{root:'2',rows:[['1','3'],['','2'],['1','5']]},steps:['代入 $f(2)$','<img onerror=alert(1)>'],diagnostic:'只檢查第 (1) 格。'};
(async()=>{
 for (const correct of [true,false]) {
    const host=createElement('div');await run(host,{correct,worked_solution});
    const section=host.children.find(n=>n.className==='worked-b1-remainder-factor');
    assert(section);
    assert.equal(section.children[1].textContent,'只檢查第 (1) 格。');
    const items=section.children[2].children;
    assert.equal(items[0].textContent,'代入 $f(2)$');
    assert.equal(items[1].textContent,'<img onerror=alert(1)>');
    assert.equal(items[1].children.length,0);
    const synthetic = section.children.find(x=>x.className==='worked-synthetic-division');
    assert(synthetic && synthetic.children[0].className==='worked-synthetic-scroll');
    const table=synthetic.children[0].children[0];
    assert.equal(table.tag,'table');
    assert.equal(table.children[1].children[2].children[2].textContent,'5');
 }
 for (const invalid of [{}, {correct:false,graded:false},{correct:false,invalid_input:true},{correct:false,status:'parse_error'},{correct:false,system_error:true}]) {
    const host=createElement('div');await run(host,{...invalid,worked_solution});
    assert(!host.children.some(n=>n.className==='worked-b1-remainder-factor'));
 }
 assert.equal(mathRuns,7);
})().catch(e=>{console.error(e);process.exitCode=1});
"""
    subprocess.run(["node","-e",js],cwd=ROOT,check=True)
