"""Selected literary lookup with explicit Russian excerpt scopes, retaining legacy spans."""
import argparse
import json
from pathlib import Path
import re
import sys
import aspect_literary_source_lookup_v4 as prior

WORK=prior.WORK
DEFAULT=WORK/'literary_locator_profile_20261030_001.json'


def expected_excerpt(eid,primary,strek):
    if eid in {r['example_id']for r in primary['book_locations']}:
        return primary['primary_witnesses'][0]['normalized_clause']
    r=next(r for r in strek['records']if r['example_id']==eid)
    text=r['book_group_text'];clause=text[text.index(')')+1:text.index('('+r['book_author']+')')].strip()
    if r['issue_id']=='AS-TI-043':return clause.removesuffix(' мать.')
    if r['issue_id']=='AS-TI-060':return clause
    return clause.removesuffix('.')


def load(profile=DEFAULT,work=WORK):
    work=Path(work).resolve();profile=Path(profile).resolve();prior.require(profile.is_relative_to(work),'Profile escapes work')
    p=prior.read(profile);prior.require(p['schema']=='aspect_literary_locator_v5'and set(p['inputs'])=={'parent_profile','excerpt_scopes'},'V5 inventory differs')
    prior.require(prior.sha(Path(prior.__file__))==p['parent_reader_sha256'],'V5 parent reader differs')
    prior.require(p['source_state_upgrades']==p['independent_expert_reviews']==0 and p['natural_frequency_assessed']is False,'V5 certification differs')
    paths={}
    for key,pin in p['inputs'].items():
        path=(work/pin['path']).resolve();prior.require(path.is_relative_to(work)and prior.sha(path)==pin['sha256'],'V5 input differs');paths[key]=path
    rows,stats=prior.load(paths['parent_profile'],work);ref=prior.read(paths['excerpt_scopes'])
    prior.require(ref['parent_query_profile_sha256']==prior.sha(work/'research_query_profile_20261030_002.json'),'Excerpt creator profile differs')
    prior.require(ref['source_state_upgrades']==ref['independent_expert_reviews']==0 and ref['natural_frequency_assessed']is False and ref['historical_records_modified']is False,'Refinement certification differs')
    primary_path=work/'reviews/platonov_attribution_review_20261028_001.json';strek_path=work/'reviews/strekhnin_work_locator_20261028_001.json'
    prior.require(prior.sha(primary_path)==ref['platonov_report_sha256']and prior.sha(strek_path)==ref['strekhnin_report_sha256'],'Original locator report differs')
    primary=prior.read(primary_path);strek=prior.read(strek_path);byid={r['example_id']:r for r in rows}
    prior.require(len(ref['records'])==len({r['example_id']for r in ref['records']})==5,'Refinement inventory differs')
    for r in ref['records']:
        g=byid[r['example_id']]
        prior.require(r['source_unit']==g['source_unit']and r['state']==g['state']and r['parent_record_id']==g['record_id'],'Refinement identity differs')
        prior.require(r['whole_original_sentence_certified']is False and r['source_isolation_lifted']is False and r['independent_semantic_review']is False and r['independent_natural_event_count']is None,'Refined excerpt cannot certify original sentence or release')
        inherited=r['inherited_whole_group_projection']
        prior.require(inherited['source_start']==g['target_source_start']and inherited['source_end']==g['target_source_end']and inherited['source_text']==g['target_source_text'],'Historical projection differs')
        projection=r['book_excerpt_projection'];expected=expected_excerpt(g['example_id'],primary,strek)
        prior.require(projection['source_text']==expected and prior.digest(expected)==r['book_excerpt_sha256'],'Selected excerpt differs from original locator match')
        for text,ga,gb,pa,pb,pt in [
            ('source_text','source_start','source_end','source_start','source_end','source_text'),
            ('frozen_candidate_text','frozen_candidate_start','frozen_candidate_end','frozen_candidate_start','frozen_candidate_end','frozen_candidate_text'),
            ('current_corrected_candidate_text','current_corrected_candidate_start','current_corrected_candidate_end','corrected_candidate_start','corrected_candidate_end','corrected_candidate_text')]:
            a,b=projection[pa]-g[ga],projection[pb]-g[ga]
            prior.require(0<a<b<len(g[text])and g[text][a:b]==projection[pt]==expected,'Refined layer projection differs')
        g['historical_target_source_span']={k:g[k]for k in ['target_source_start','target_source_end','target_source_text','target_source_text_sha256','target_scope']}
        g.update(target_source_start=projection['source_start'],target_source_end=projection['source_end'],target_source_text=expected,target_source_text_sha256=prior.digest(expected),target_scope='selected_book_russian_excerpt_not_original_sentence_certification',effective_book_excerpt_projection=projection,excerpt_refinement_id=r['refinement_id'],excerpt_alignment_kind=r['alignment_kind'],book_russian_tail_not_covered_by_excerpt=r['book_russian_tail_not_covered_by_excerpt'],book_excerpt_verbatim_original_sentence_certified=False)
    prior.require(all(not re.search('[\u4e00-\u9fff]',r['target_source_text'])for r in rows),'Unexpected Chinese text in selected literary targets')
    stats.update(refined_archive_groups=5,refined_default_groups=0,refined_candidate_groups=1,refined_withheld_groups=4,whole_original_sentence_certified=False,new_expert_results=0)
    return rows,stats


def main():
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser(description='文学回查005：俄文目标细化，保留历史整组范围和异文条件。')
    p.add_argument('command',choices=['stats','show','search']);p.add_argument('--profile',type=Path,default=DEFAULT);p.add_argument('--work-root',type=Path,default=WORK);p.add_argument('--include-candidates',action='store_true');p.add_argument('--id');p.add_argument('--term',action='append');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=10);a=p.parse_args()
    if a.offset<0 or not 1<=a.limit<=100:p.error('offset must be nonnegative; limit must be 1-100')
    if a.command=='show'and not a.id:p.error('show requires --id')
    if a.command=='search'and(not a.term or any(not t.strip()for t in a.term)):p.error('search requires nonempty --term')
    try:
        rows,stats=load(a.profile,a.work_root);chosen=prior.select(rows,a.include_candidates)
        out=dict(stats,visible_groups=len(chosen),warning_zh='目标是教材选中的俄文片段，不是完整原句或语义金标；历史范围、补词、地名异文和原作续文分别保留，隔离不放行。')
        if a.command!='stats':
            if a.command=='show':chosen=[r for r in chosen if r['example_id']==a.id]
            else:chosen=[r for r in chosen if all(t.casefold()in '\n'.join([r['located_author'],r['located_work'],r['target_source_text']]).casefold()for t in a.term)]
            out.update(matching_groups=len(chosen),records=chosen[a.offset:a.offset+a.limit])
    except(ValueError,KeyError,TypeError,OSError,StopIteration)as exc:p.exit(2,f'Literary locator v5 verification failed: {exc}\n')
    print(json.dumps(out,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
