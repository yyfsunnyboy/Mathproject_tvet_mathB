"""U5 candidate: verify source identity and grading without the formal DB."""
from collections import defaultdict
import pytest
from agent_domains_candidate.elective_a1_u05_integration.binding import ReviewedBinding
from agent_domains_candidate.elective_a1_u05_integration import source_contracts as src
from agent_domains_candidate.elective_a1_u05_integration.checkers import grade_details, equivalent

@pytest.fixture(scope='module')
def binding():
    return ReviewedBinding()

@pytest.mark.parametrize('key',src.ORDERED_KEYS)
def test_every_u05_source_20_seeds(binding,key):
    seen=set()
    for seed in range(20):
        q=binding.build_local(key,seed)
        gold=q['answer']
        assert q['question_text'] and len(q['hints'])==3 and q['reference_solution']
        assert grade_details(q,gold)[0] is True
        wrong=dict(gold)
        first=next(iter(wrong))
        wrong[first]='@@INVALID@@'
        assert grade_details(q,wrong)[0] is False
        wrong.pop(first)
        assert grade_details(q,wrong)[0] is False
        seen.add(q['question_text'])
        assert q['variant']==(seed!=0 and key not in src.FIXED_KEYS)
    assert len(seen)==(1 if key in src.FIXED_KEYS else 20)

@pytest.mark.parametrize('key,expected',[
    ('ex1',{'upper':'2+1/n','lower':'2-1/n','area':'2','geometry':'2'}),
    ('pr1',{'upper':'(n+1)/(2*n)','lower':'(n-1)/(2*n)','area':'1/2','geometry':'1/2'}),
    ('ex2',{'sum':'b^4*(n+1)^2/(4*n^2)','area':'b^4/4'}),
    ('pr2',{'sum':'b^3*(n+1)*(2*n+1)/(6*n^2)','area':'b^3/3'}),
    ('ex3',{'answer1':'-2/3'}),('pr3',{'answer1':'-1/6'}),
    ('ex4',{'function':'x^3/3+5*x^2/2-4*x+C'}),
    ('pr4',{'function':'x^3-x^2+x-2'}),
    ('ex5',{'answer1':'60','answer2':'70'}),('pr5',{'answer1':'-16','answer2':'-6'}),
    ('ex6',{'a':'3','b':'9'}),('pr6',{'a':'3','b':'2'}),
    ('ex7',{'answer1':'8','answer2':'32','answer3':'16'}),('pr7',{'answer1':'3','answer2':'6','answer3':'22'}),
    ('ex8',{'f':'2*x-3','a':'5,-2'}),('pr8',{'f':'3','a':'-2/3'}),
    ('ex9',{'answer1':'205/3','answer2':'99/4'}),('pr9',{'answer1':'3','answer2':'17/4'}),
    ('ex10',{'answer1':'13'}),('pr10',{'answer1':'19/3'}),
    ('ex11',{'answer1':'37/12'}),('pr11',{'answer1':'1/2'}),
    ('ex12',{'answer1':'6'}),('pr12',{'answer1':'2'}),
    ('ex13',{'answer1':'15'}),('pr13',{'answer1':'5/2'}),
    ('ex14',{'answer1':'25*pi/4'}),('pr14',{'answer1':'8*pi/3-2*sqrt(3)'}),
    ('ex15',{'mean':'12','c':'6,2'}),('pr15',{'mean':'2','c':'4,2'}),
    ('ex16',{'distance':'90','speed':'10'}),
    ('tf1',{'answer':'○'}),('tf2',{'answer':'×'}),('tf3',{'answer':'○'}),('tf4',{'answer':'×'}),('tf5',{'answer':'×'}),
    ('basic1',{'function':'-x^3+2*x^2-1'}),('basic2',{'answer1':'32','answer2':'15'}),
    ('basic3',{'a':'-4'}),('basic4',{'answer1':'0','answer2':'13','answer3':'25'}),
    ('basic5',{'answer1':'13'}),('basic6',{'answer1':'73/4'}),('basic7',{'answer1':'8/3'}),
    ('basic8',{'answer1':'1/2'}),('basic9',{'answer1':'-3'}),('basic10',{'answer1':'9*pi/4+15'}),
    ('basic11',{'function':'x^2-4*x+3'}),('basic12',{'a':'2,0,1'}),
    ('adv13',{'choices':'1,3,4'}),
    ('adv14',{'A':'(1,0)','B':'(-1,0)','area':'4*k/3+3/k','k':'3/2','minimum':'4'}),
    ('adv15',{'a':'0','b':'2','maximum':'44/15'}),('adv16',{'a':'10','b':'3'}),('adv17',{'a':'2','b':'1','c':'0'}),
])
def test_pdf_independently_calculated_original(binding,key,expected):
    q=binding.build_local(key,0)
    assert grade_details(q,expected)[0] is True

def test_antiderivative_requires_arbitrary_constant(binding):
    q=binding.build_local('ex4',0)
    assert grade_details(q,{'function':'x^3/3+5*x^2/2-4*x'})[0] is False
    assert grade_details(q,{'function':'x^3/3+5*x^2/2-4*x+2*C'})[0] is True
    assert grade_details(q,{'function':'x^3/3+5*x^2/2-4*x+x*C'})[0] is False
