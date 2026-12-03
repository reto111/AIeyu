"""Current project query with explicit historical projection width; no text/state edits."""
import argparse
import collections
import json
from pathlib import Path
import sys
import aspect_research_lookup_v3 as prior

WORK = prior.WORK
DEFAULT = WORK / 'research_query_profile_20261030_002.json'
LAYER_FIELDS = {
    'source_text': ('source_start','source_end','source_start','source_end'),
    'frozen_candidate_text': ('frozen_candidate_start','frozen_candidate_end',
                              'frozen_candidate_start','frozen_candidate_end'),
    'current_corrected_candidate_text': ('corrected_candidate_start',
                                        'corrected_candidate_end',
                                        'corrected_candidate_start','corrected_candidate_end'),
}
WARNING = prior.WARNING + (' 所存关系投影含5条整组范围、10条子片段范围；'
          '整组范围可以包含其他子项及汉译，几何相交不能认证每段原作归属。')


def scope_record(group, rel, group_projection):
    layers = {}
    projection = rel['target_projection']
    for layer,(ga,gb,pa,pb) in LAYER_FIELDS.items():
        a,b = projection[pa],projection[pb]
        prior.require(group_projection[ga] <= a < b <= group_projection[gb], 'Scope target escapes group')
        whole = (a,b) == (group_projection[ga],group_projection[gb])
        layers[layer] = dict(kind='whole_group_record' if whole else 'subgroup_record',
                            group_start=group_projection[ga],group_end=group_projection[gb],
                            projection_start=a,projection_end=b,
                            group_codepoints=group_projection[gb]-group_projection[ga],projection_codepoints=b-a)
    return dict(example_id=group['example_id'],source_unit=group['source_unit'],
                state=group['state'],record_id=rel['record_id'],role=rel['role'],layers=layers,
                scope_is_not_quote_work_attribution=True,
                multi_subitem_attribution_caution=group['example_id']=='aspect.ch02.s04.03.example.009.01')


def load(profile=DEFAULT):
    profile = Path(profile).resolve()
    prior.require(profile.parent == WORK.resolve(), 'Profile must remain in source workspace')
    spec = prior.read(profile)
    prior.require(spec['schema']=='aspect_research_query_v4'
                  and set(spec['inputs'])=={'parent_profile','scope_audit'},'V4 profile inventory differs')
    prior.require(spec['parent_reader_sha256']==prior.sha(Path(prior.__file__)), 'Parent reader differs')
    prior.require(spec['source_state_upgrades']==spec['independent_expert_reviews']==0
                  and spec['natural_frequency_assessed']is False,'V4 certification differs')
    paths = {}
    for name,pin in spec['inputs'].items():
        path = prior.local(WORK,pin['path'])
        prior.require(prior.sha(path)==pin['sha256'],'V4 input differs: '+name)
        paths[name] = path
    data = prior.load(paths['parent_profile'])
    groups = {g['example_id']:g for g in data['core']['rows']}
    actual = [scope_record(groups[eid],rel,prior.parent.span_projection(data,groups[eid]['source_unit'],groups[eid]['source_start'],groups[eid]['source_end'])) for eid,rels in data['source_provenance'].items() for rel in rels]
    audit = prior.read(paths['scope_audit'])
    prior.require(audit['parent_profile_sha256']==prior.sha(paths['parent_profile'])
                  and audit['records']==actual,'Projection scope audit differs')
    for layer in LAYER_FIELDS:
        prior.require(collections.Counter(r['layers'][layer]['kind']for r in actual)=={
            'whole_group_record':5,'subgroup_record':10},'Projection scope inventory differs')
    index = {(r['example_id'],r['record_id']):r for r in actual}
    for eid,rels in data['source_provenance'].items():
        for rel in rels:
            rel['stored_projection_scope_by_layer'] = index[(eid,rel['record_id'])]['layers']
            rel['scope_is_not_quote_work_attribution'] = True
    data.update(current_profile_sha256=prior.sha(profile),projection_scope_records=actual)
    return data


def citation(data,group,layer,include_candidates):
    row = prior.citation(data,group,layer,include_candidates)
    info = row['source_provenance']
    info['selected_layer_projection_scopes'] = [dict(record_id=r['record_id'],
        kind=r['stored_projection_scope_by_layer'][layer]['kind'])for r in info['records']]
    info['projection_scope_note'] = ('所存整组/子段投影是关系定位范围；整组提示可含其他子项，'
                                   '不认证任意引句的作品归属或语义支持。')
    return row


def main():
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser(description='全书查询004：显式显示整组与子片段关系范围。')
    p.add_argument('command',choices=['stats','show','search']);p.add_argument('--profile',type=Path,default=DEFAULT)
    p.add_argument('--include-candidates',action='store_true');p.add_argument('--layer',choices=list(LAYER_FIELDS),default='current_corrected_candidate_text')
    p.add_argument('--id',action='append');p.add_argument('--term',action='append');p.add_argument('--match',choices=['substring','cyrillic_form'],default='substring')
    p.add_argument('--only-with-context',action='store_true');p.add_argument('--only-with-provenance',action='store_true');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=10);a=p.parse_args()
    if a.offset<0 or not 1<=a.limit<=100:p.error('offset must be nonnegative; limit must be 1-100')
    if a.command=='show'and(not a.id or any(not t.strip()for t in a.id)):p.error('show requires nonempty --id')
    if a.command=='search'and(not a.term or any(not t.strip()for t in a.term)):p.error('search requires nonempty --term')
    try:
        data=load(a.profile);eligible=prior.select(data['core']['rows'],a.include_candidates)
        summaries={g['example_id']:prior.parent.contexts(data,g,a.include_candidates)for g in eligible}
        selected=[g for g in eligible if(not a.only_with_context or any(summaries[g['example_id']][k]for k in ['scope_cue_records','unstarred_exact_fragments','book_marker_records']))and(not a.only_with_provenance or g['example_id']in data['source_provenance'])]
        ids={g['example_id']for g in selected};scope_counts=collections.Counter(r['layers'][a.layer]['kind']for r in data['projection_scope_records']if r['example_id']in ids)
        value=dict(profile_sha256=data['current_profile_sha256'],frozen_source_groups=2178,eligible_groups=len(eligible),selected_groups=len(selected),groups_with_source_provenance=sum(g['example_id']in data['source_provenance']for g in selected),selected_layer=a.layer,archived_provenance_groups=15,archived_projection_scopes={'whole_group_record':5,'subgroup_record':10},selected_projection_scopes=dict(scope_counts),source_state_upgrades=0,independent_expert_reviews=0,natural_frequency_assessed=False,warning_zh=WARNING)
        value.update(groups_with_scope_context=sum(summaries[g['example_id']]['scope_cue_records']>0 for g in selected),groups_with_unstarred_fragments=sum(summaries[g['example_id']]['unstarred_exact_fragments']>0 for g in selected),groups_with_book_markers=sum(summaries[g['example_id']]['book_marker_records']>0 for g in selected),visible_literary_locators=sum(any(r['role']!='scholarly_plot_summary_parallel_not_direct_fiction_quote'for r in data['source_provenance'].get(g['example_id'],[]))for g in selected))
        if a.command!='stats':
            if a.command=='show':chosen=[g for g in selected if g['example_id']in set(a.id)]
            else:
                found=prior.search([dict(g,candidate_text=g[a.layer])for g in selected],a.term,'candidate_text',a.match);byid={g['example_id']:g for g in selected};chosen=[byid[g['example_id']]for g in found];value.update(query_terms=a.term,match_mode=a.match,search_scope='selected_group_text_only_not_provenance_or_context_notes')
            value.update(matching_groups=len(chosen),records=[citation(data,g,a.layer,a.include_candidates)for g in chosen[a.offset:a.offset+a.limit]])
            if a.command=='search':
                matches={g['example_id']:g['literal_matches']for g in found}
                for row in value['records']:row['literal_matches']=matches[row['example_id']]
    except(ValueError,KeyError,TypeError,OSError)as exc:p.exit(2,f'Research v4 verification failed: {exc}\n')
    print(json.dumps(value,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
