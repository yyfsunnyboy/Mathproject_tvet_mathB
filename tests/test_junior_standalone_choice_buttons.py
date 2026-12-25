"""Standalone junior letter choices use the existing tap-to-submit UI, not selects."""
import importlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
JS = r"""
const fs=require('fs'); const html=fs.readFileSync(process.argv[1],'utf8');
const slice=(a,b)=>html.slice(html.indexOf('        function '+a+'('),html.indexOf('        function '+b+'('));
let currentQuestion=null, sent=[];
function cls(){const s=new Set();return {add:x=>s.add(x),remove:(...xs)=>xs.forEach(x=>s.delete(x)),toggle:(x,v)=>v?s.add(x):s.delete(x),contains:x=>s.has(x)};}
const questionChoices={children:[],style:{},classList:cls(),set innerHTML(v){this.children=[];},appendChild(b){this.children.push(b);},querySelectorAll(){return this.children;}};
const document={createElement(){return {classList:cls(),attributes:{},setAttribute(k,v){this.attributes[k]=v;},addEventListener(k,f){this[k]=f;},blur(){}};}};
const answerInput={value:''}, submitBtn={disabled:false,onclick(){sent.push(buildCheckAnswerPayload(answerInput.value));}};
const isProcessing=false, PAGE_SKILL_ID='', CHAPTER_ASSESSMENT=false, window={};
const isVerifiedElectivePayload=()=>false, math3ALiteralNativeChoicePart=()=>null, isTableFillQuestion=()=>false, isDrawingQuestion=()=>false;
const resolveMultiPartFields=p=>p.answer_contract?.parts||[], getSkillId=()=>'', collectMultiPartAnswers=()=>({mixed:'kept'});
const resetQuestionScroll=()=>{}, requestAnimationFrame=()=>{}, renderMathContent=()=>{}, updateChoiceGridLayout=()=>{}, choicesLookLikeLongEquations=()=>false, choicePlainLength=()=>1;
const resolveStemStructure=()=>null, stripEmbeddedAbcdChoicesFromStem=()=>{throw Error('junior stem options stripped')};
const api=new Function('document','questionChoices','answerInput','submitBtn','window','getSkillId','PAGE_SKILL_ID','CHAPTER_ASSESSMENT','isProcessing','math3ALiteralNativeChoicePart','isVerifiedElectivePayload','isTableFillQuestion','resolveMultiPartFields','collectMultiPartAnswers','isDrawingQuestion','resetQuestionScroll','requestAnimationFrame','renderMathContent','updateChoiceGridLayout','choicesLookLikeLongEquations','choicePlainLength','resolveStemStructure','stripEmbeddedAbcdChoicesFromStem',
`let currentQuestion=null; ${slice('juniorStandaloneLetterChoicePart','resetQuestionScroll')} ${slice('isMultiPartQuestion','clearSubquestionInputs')} ${slice('renderChoices','stripEmbeddedAbcdChoicesFromStem')} ${slice('buildCheckAnswerPayload','shouldIgnoreCheckAnswerResponse')} ${slice('resolveQuestionText','previewQuestionText')} return {juniorStandaloneLetterChoicePart,getChoiceItems,isMultiPartQuestion,renderChoices,buildCheckAnswerPayload,resolveQuestionText,set(p){currentQuestion=p}};`)(document,questionChoices,answerInput,submitBtn,window,getSkillId,PAGE_SKILL_ID,CHAPTER_ASSESSMENT,isProcessing,math3ALiteralNativeChoicePart,isVerifiedElectivePayload,isTableFillQuestion,resolveMultiPartFields,collectMultiPartAnswers,isDrawingQuestion,resetQuestionScroll,requestAnimationFrame,renderMathContent,updateChoiceGridLayout,choicesLookLikeLongEquations,choicePlainLength,resolveStemStructure,stripEmbeddedAbcdChoicesFromStem);
submitBtn.onclick=()=>sent.push(api.buildCheckAnswerPayload(answerInput.value));
// Exercise the real snapshot's choice expression; this must not materialize
// derived choices in currentQuestion and lose the old multipart submit route.
const snapshotSource=slice('snapshotPracticeQuestion','isEngineeringFieldKey');
const expression=snapshotSource.match(/const choices = ([^;]+);/)[1];
const snapshotChoices=new Function('payload','juniorStandaloneLetterChoicePart','getChoiceItems','return '+expression);
const result=JSON.parse(process.argv[2]).map(p=>{
 api.set({...p,choices:snapshotChoices(p,api.juniorStandaloneLetterChoicePart,api.getChoiceItems)}); sent=[]; answerInput.value='';
 const part=api.juniorStandaloneLetterChoicePart(p);
 if(!part)return {native:false,multi:api.isMultiPartQuestion(p)};
 api.renderChoices(p);
 const labels=questionChoices.children.map(b=>b.textContent);
 questionChoices.children[0].click(); questionChoices.children.at(-1).click();
 return {native:true,multi:api.isMultiPartQuestion(p),labels,submissions:sent.map(x=>x.answer),stem:api.resolveQuestionText(p),selected:questionChoices.children.map(b=>b.attributes['aria-pressed'])};
});
process.stdout.write(JSON.stringify(result));
"""


def test_every_junior_1down_standalone_letter_choice_keeps_grading_contract():
    cases, rejected = [], []
    for code in ('11','12','13','21','22','31','32','41','42','51','61'):
        d = importlib.import_module(f'core.junior_kangxuan_1down_{code}_candidate')
        for op,n in d.OPERATIONS.items():
            q = d.generate(n, 7)
            q['skill_id'] = d.skill_for(n)
            ps = q.get('answer_contract', {}).get('parts', [])
            if not ps: continue
            p = ps[0]
            cs = p.get('choices', [])
            values = [str(c.get('value',c.get('label','')) if isinstance(c,dict) else c) for c in cs]
            if len(ps)==1 and p.get('input_type')=='select' and 2<=len(cs)<=6 and values==list('ABCDEF'[:len(cs)]):
                cases.append(q)
            elif p.get('input_type') in ('multi_select','select') or len(ps)>1:
                rejected.append(q)
    assert len(cases) >= 20
    # Rejected cases include actual mixed and multi-select payloads.
    assert any(len(q['answer_contract']['parts'])>1 for q in rejected)
    assert any(q['answer_contract']['parts'][0].get('input_type')=='multi_select' for q in rejected)
    node=shutil.which('node')
    if not node: pytest.skip('Node.js required')
    # Avoid command-line length limits by passing small batches; no protected materials are sent.
    output=[]
    for q in cases+rejected:
        data={k:v for k,v in q.items() if k in ('question_text','question','skill_id','answer_contract','answer_type','graded','choices','options','choices_display')}
        proc=subprocess.run([node,'-e',JS,str(ROOT/'templates/index.html'),json.dumps([data],ensure_ascii=False)],capture_output=True,text=True,encoding='utf-8',check=True)
        output.extend(json.loads(proc.stdout))
    for q,result in zip(cases,output):
        part=q['answer_contract']['parts'][0]
        choices=part['choices']
        assert result['native'] and not result['multi']
        assert result['submissions']==[{part['key']:'A'},{part['key']:chr(64+len(choices))}]
        assert result['selected']==['false']*(len(choices)-1)+['true']
        assert result['stem']==q['question_text'].strip()
        for i,(choice,label) in enumerate(zip(choices,result['labels'])):
            letter=chr(65+i)
            text=choice.get('text','').strip() if isinstance(choice,dict) else ''
            assert label==(f'({letter}) {text}' if text and text!=letter else letter)
    assert all(not r['native'] for r in output[len(cases):])
