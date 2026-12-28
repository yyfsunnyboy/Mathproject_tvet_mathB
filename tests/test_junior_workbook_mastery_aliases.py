import pytest
from core import junior_workbook_catalog as cat


def slot(op, skill='jh_test', parent='kx115-wb-2down-2-1-section_basic-001', stage='assessment'):
    return dict(operation=op, mastery_type=op, skill_id=skill, workbook_parent_anchor_id=parent,
                graded=True, stage=stage, source_anchor_id=parent+'-'+op)


@pytest.fixture
def setup_alias(monkeypatch):
    a,b,c='junior_kx_wb_a','junior_kx_wb_b','junior_kx_wb_c'
    catalog={'a':slot(a),'b':slot(b),'c':slot(c), 'other':dict(operation='textbook_a',skill_id='jh_test',stage='basic',graded=True)}
    entry=dict(bundle_sha256='verified-bundle',package_files={'workbook_catalog.json':'verified-catalog'})
    config=dict(bundle_sha256='verified-bundle',catalog_sha256='verified-catalog',aliases={b:a,c:a})
    monkeypatch.setattr(cat,'_reviewed_mastery_alias_manifest',lambda:{'domain':config})
    return a,b,c,catalog,entry,config


def test_workbook_alias_only_changes_mastery_and_preserves_original_slots(setup_alias):
    a,b,c,original,entry,config=setup_alias
    updated=cat.apply_reviewed_mastery_aliases(original,'domain',entry)
    assert set(updated)==set(original) and original['b']['mastery_type']==b
    assert updated['b']==dict(original['b'],mastery_type=a) and updated['c']==dict(original['c'],mastery_type=a)
    assert updated['other']==original['other'] and updated['a']==original['a']


@pytest.mark.parametrize('bad',['stale_bundle','stale_catalog','missing','cycle','chain','cross_skill','cross_parent','cross_stage','legacy_target','duplicate'])
def test_invalid_mapping_never_changes_or_hides_generator(setup_alias,bad):
    a,b,c,original,entry,config=setup_alias
    if bad=='stale_bundle':config['bundle_sha256']='different'
    if bad=='stale_catalog':config['catalog_sha256']='different'
    if bad=='missing':config['aliases']={b:'unknown'}
    if bad=='cycle':config['aliases']={b:a,a:b}
    if bad=='chain':config['aliases']={b:a,c:b}
    if bad=='cross_skill':original['b']=dict(original['b'],skill_id='jh_other')
    if bad=='cross_parent':original['b']=dict(original['b'],workbook_parent_anchor_id='kx115-wb-2down-other')
    if bad=='cross_stage':original['b']=dict(original['b'],stage='advanced')
    if bad=='legacy_target':config['aliases']={b:'textbook_a'}
    if bad=='duplicate':original['dup']=dict(original['b'])
    assert cat.apply_reviewed_mastery_aliases(original,'domain',entry)==original