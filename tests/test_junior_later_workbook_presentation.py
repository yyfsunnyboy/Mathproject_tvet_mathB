"""Portable synthetic presentation and initial-load regression, no source material."""
import base64,json,shutil,subprocess
from pathlib import Path
from xml.etree import ElementTree as E
import pytest
from core.junior_workbook_presentation import normalize_workbook_presentation as normalize

N='{http://www.w3.org/2000/svg}'
ROOT=Path(__file__).resolve().parents[1]

def payload(book,op,body,box='0 0 1200 1000'):
    volume={'2down':'2\u4e0b','3up':'3\u4e0a','3down':'3\u4e0b'}[book]
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}"><svg viewBox="{box}">{body}</svg></svg>'
    return {'skill_id':'jh_\u6578\u5b78'+volume+'_Test','problem_type_id':f'junior_kx_wb_{book}_{op}',
            'question_text':'Given','correct_answer':{'part_1':'3'},'answer_contract':{'parts':[{'key':'part_1'}]},
            'image_base64':'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode(),
            'visual_spec':{'kind':'image','placement':'stem'}}

def svg(q):return E.fromstring(base64.b64decode(q['image_base64'].split(',',1)[1]))
def vals(q,tag):return [(e.text,dict(e.attrib)) for e in svg(q).iter(N+tag)]
def unchanged(before,after):
    for k in ('problem_type_id','skill_id','correct_answer','answer_contract'):assert before[k]==after[k]

def test_book4_axis_labels_keep_geometry_and_remove_only_duplicates():
    q=payload('2down','21_b07a','<line x1="0" y1="1" x2="2" y2="3"/><text paint-order="stroke" x="100" y="120">x</text><text paint-order="stroke" x="60" y="64">y</text><text x="60" y="140">x</text><text transform="rotate(-90)">y</text><text x="80" y="45">B(0,7)</text>')
    r=normalize(q);unchanged(q,r)
    assert vals(q,'line')==vals(r,'line')
    assert [v[0] for v in vals(r,'text')]==['x','y','B(0,7)']
    assert vals(r,'text')[1][1]['y']=='27'
    assert normalize(dict(q,skill_id='jh_\u6578\u5b781\u4e0b_Test'))==dict(q,skill_id='jh_\u6578\u5b781\u4e0b_Test')

def test_book4_gallery_preserves_every_vertex_and_value():
    b=''
    for i in range(4):
        x=10+(i%2)*600;y=10+(i//2)*500
        b+=f'<rect x="{x}" y="{y}" width="580" height="480" fill="none" stroke="#999"/><line x1="{x+15}" y1="{y+30}" x2="{x+200}" y2="{y+450}"/>'
        for j,v in enumerate([f'({chr(65+i)})','P','Q','R','S','M','3','2','4','5']):
            b+=f'<text x="{x+30+j*20}" y="{y+30+j*52}">{v}</text>'
    q=payload('2down','ch4_u03',b);r=normalize(q);unchanged(q,r)
    assert r['visual_spec']['choice_panels'] and len(svg(r))==4
    assert vals(q,'text')==vals(r,'text') and vals(q,'line')==vals(r,'line')

def test_book5_geometry_panels_keep_polygons_and_angle_values():
    b='<rect width="1080" height="860" fill="white"/>'
    for i in range(4):
        x=(i%2)*540;y=(i//2)*430
        b+=f'<polygon points="{x+50},{y+300} {x+450},{y+300} {x+200},{y+140}"/><text x="{x+60}" y="{y+42}">({chr(65+i)})</text><text x="{x+200}" y="{y+260}">40\u00b0</text><text x="{x+220}" y="{y+260}">50\u00b0</text>'
    q=payload('3up','ch1_u03',b,'0 0 1080 860');r=normalize(q);unchanged(q,r)
    assert r['visual_spec']['choice_panels'] and len(svg(r))==4
    assert vals(q,'polygon')==vals(r,'polygon')
    assert [v[0] for v in vals(q,'text')]==[v[0] for v in vals(r,'text')]
    assert vals(q,'text')[1][1]['x']!=vals(r,'text')[1][1]['x']

def test_book5_reference_and_four_grid_options():
    b='<rect width="1140" height="800" fill="white"/>'
    for i in range(5):
        x=i%3*380;y=i//3*400;label='\u539f\u5716' if i==0 else f'({chr(64+i)})'
        b+=f'<line x1="{x+10}" y1="{y+20}" x2="{x+10}" y2="{y+300}"/><polygon points="{x+30},{y+30} {x+60},{y+30} {x+60},{y+60} {x+30},{y+60}"/><text x="{x+190}" y="{y+375}">{label}</text>'
    q=payload('3up','ch1_u04',b,'0 0 1140 800');r=normalize(q);unchanged(q,r)
    assert r['visual_spec']['choice_panels'] and len(svg(r))==5
    for tag in ('line','polygon','text'):assert vals(q,tag)==vals(r,tag)

def test_book6_boxplot_median_and_spacing_are_display_only():
    b='<line x1="100" y1="38" x2="100" y2="92" stroke="#193c4a" stroke-width="4"/><line x1="200" y1="138" x2="200" y2="192" stroke="#193c4a" stroke-width="4"/>'
    for i in range(0,101,5):b+=f'<line x1="{i+10}" y1="235" x2="{i+10}" y2="244"/><text x="{i+10}" y="274.00">{i}</text>'
    q=payload('3down','21_b05',b,'0 0 900 300');r=normalize(q);unchanged(q,r)
    assert [int(t[0]) for t in vals(r,'text')]==list(range(0,101,10))
    assert r['question_text']!=q['question_text']
    lines=vals(r,'line');assert len(lines)==len(vals(q,'line')) and all(v[1]['stroke']=='#b45309' for v in lines[:2])
    for a,z in zip(vals(q,'line'),lines):assert all(a[1][k]==z[1][k] for k in ('x1','x2','y1','y2'))

def test_later_junior_load_guard_bounded_reload_scoped_before_question():
    node=shutil.which('node')
    if not node:pytest.skip('Node.js required')
    code=r'''
const fs=require('fs');const html=fs.readFileSync(process.argv[1],'utf8');const a=html.indexOf('        function juniorPracticeAssetsReady(');const b=html.indexOf("        window.addEventListener('DOMContentLoaded'",a);const fn=html.slice(a,b);
const run=new Function('scope','ready','retried',`
 const PAGE_SKILL_ID=scope,getSkillId=()=>scope,location={pathname:'/practice/x',search:'',reload(){reloaded++}};
 let reloaded=0;const state=new Map(retried?[['junior-practice-asset-retry:/practice/x','1']]:[]),sessionStorage={getItem:k=>state.get(k),setItem:(k,v)=>state.set(k,v),removeItem:k=>state.delete(k)};
 const window=ready?{location,MultipartFieldRenderer:{render(){}},ScratchpadBackgroundLayer:{},VisualSpecRuntime:{}}:{location};
 const document={querySelector:()=>({sheet:ready?{}:null}),createElement:()=>({addEventListener(){}})};
 const submitBtn={},answerInput={},questionText={appendChild(){this.hasRetry=true}};const setTimeout=(cb)=>cb();
 ${fn}
 const result=juniorPracticeAssetsReady();return {result,reloaded,disabled:!!submitBtn.disabled,retry:!!questionText.hasRetry,marker:state.size};`);
console.log(JSON.stringify([run('jh_\u6578\u5b781\u4e0a_Test',false,false),run('jh_\u6578\u5b782\u4e0b_Test',false,false),run('jh_\u6578\u5b783\u4e0a_Test',false,true),run('jh_\u6578\u5b783\u4e0b_Test',true,true)]));
'''
    actual=json.loads(subprocess.run([node,'-e',code,str(ROOT/'templates/index.html')],capture_output=True,text=True,check=True,encoding='utf8').stdout)
    assert actual==[{'result':True,'reloaded':0,'disabled':False,'retry':False,'marker':0},
                    {'result':False,'reloaded':1,'disabled':True,'retry':False,'marker':1},
                    {'result':False,'reloaded':0,'disabled':True,'retry':True,'marker':1},
                    {'result':True,'reloaded':0,'disabled':False,'retry':False,'marker':0}]