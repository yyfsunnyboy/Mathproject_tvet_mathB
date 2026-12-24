"""No external rendering promise may block a junior linear retry."""
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]

def test_never_ready_mathjax_does_not_delay_verdict_or_reuse_previous_host():
    script=r"""
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
let timers=[];
function make(){
    const n={children:[],ownText:'',attributes:{},parent:null,
        set textContent(v){this.children.forEach(c=>c.parent=null);this.children=[];this.ownText=v;},
        get textContent(){return this.ownText+this.children.map(c=>c.textContent).join('');},
        get isConnected(){return this.connected||!!this.parent?.isConnected;},
        setAttribute(k,v){this.attributes[k]=v;},
        appendChild(c){this.children.push(c);c.parent=this;},
        querySelectorAll(sel){return this.children.flatMap(c=>
            [...(c.attributes['data-math-display']?[c]:[]),...c.querySelectorAll(sel)]);}
    };return n;
}
const window={MathDisplayNormalizer:{typesetMathDisplay:()=>new Promise(()=>{})}};
vm.runInNewContext(fs.readFileSync('static/js/correct_answer_feedback.js','utf8'),{
window,document:{createElement:make},setTimeout:f=>{timers.push(f);return timers.length},clearTimeout:()=>{},console
});
const root=make();root.connected=true;
const fx=window.CorrectAnswerFeedback;
assert.equal(fx.renderNonBlocking(root,{correct:false,result:"Wrong",correct_answer_display:{value:"\\(\\frac{5}{6}\\)"}}),undefined);
const first=root.children[0];
assert(root.textContent.includes("Wrong"));
timers[0]();
assert(root.textContent.includes("(5)/(6)"));
fx.renderNonBlocking(root,{correct:true,result:"Right",correct_answer_display:{value:"x=7"}});
assert.equal(first.isConnected,false);
timers[0]();
assert(root.textContent.includes("Right"));
assert(!root.textContent.includes("Wrong"));
assert(root.textContent.includes("x=7"));
"""
    subprocess.run(["node","-e",script],cwd=ROOT,check=True)

def test_six_local_mathml_lines_preserve_fractions_without_mathjax():
    from core.junior_kangxuan_32_candidate import generate, skill_for
    import json
    inputs=[dict(generate(28,seed),skill_id=skill_for(28)) for seed in range(20)]
    js=r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
function make(tag){return {tag,children:[],textContent:'',style:{},attrs:{},
appendChild(x){this.children.push(x)},setAttribute(k,v){this.attrs[k]=v}}}
const window={};
vm.runInNewContext(fs.readFileSync('static/js/junior_linear_stem.js','utf8'),{window,document:{createElement:make,createElementNS:(ns,tag)=>make(tag)}});
for(const p of JSON.parse(fs.readFileSync(0,'utf8'))){
    const host=make('div');
    assert(window.JuniorLinearStem.render(host,p));
    const list=host.children[0].children[1];
    assert.equal(list.children.length,6);
    assert.equal(list.children[3].children[0].textContent,'(4)');
    assert.equal(list.children[3].children[1].children[0].children[0].tag,'mfrac');
    assert(list.children.every(row=>row.style.cssText.includes('overflow:visible')));
    const expr=list.children[4].children[1].attrs['aria-label'];
    assert(!expr.includes('\\frac') && expr.includes('/'));
}
"""
    subprocess.run(["node","-e",js],cwd=ROOT,check=True,input=json.dumps(inputs,ensure_ascii=True).encode())
