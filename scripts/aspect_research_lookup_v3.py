"""Whole-book query with target-scoped provenance; eligibility and wording remain inherited."""
import argparse,collections,json,re
from pathlib import Path
import pymupdf
import aspect_research_lookup_v2 as parent
import aspect_literary_source_lookup_v4 as literary
from aspect_corpus_search import local,select,search
from aspect_judgment_scope_lookup import read,sha,digest
from aspect_scope_union_lookup import require
WORK=Path(__file__).resolve().parents[1]/'data/processed/aspect_reference'
DEFAULT=WORK/'research_query_profile_20261030_001.json'
WARNING=parent.WARNING+' 追加来源提示只及绑定目标片段；文学对应、版本异文和教学概述不认证整组原作原句，没有提示也不表示来源已核。'

def load(profile=DEFAULT):
 profile=Path(profile).resolve();work=profile.parent;require(work==WORK.resolve(),'Profile must remain in the source workspace');p=read(profile)
 require(p['schema']=='aspect_research_query_v3'and set(p['inputs'])=={'parent_profile','literary_profile','brothers_summary'},'Research v3 inventory differs');require(p['source_state_upgrades']==p['independent_expert_reviews']==0 and p['natural_frequency_assessed']is False,'Research v3 certification differs');require(sha(Path(parent.__file__))==p['parent_reader_sha256']and sha(Path(literary.__file__))==p['literary_reader_sha256'],'Research reader dependency differs');paths={}
 for key,pin in p['inputs'].items():
  f=local(work,pin['path']);require(sha(f)==pin['sha256'],'Research v3 input differs: '+key);paths[key]=f
 data=parent.load(paths['parent_profile']);rows,stats=literary.load(paths['literary_profile'],work);byid={g['example_id']:g for g in data['core']['rows']};links=collections.defaultdict(list)
 def bind(g,record,a,b):
  require(record['example_id']==g['example_id']and record['source_unit']==g['source_unit']and record['state']==g['state'],'Provenance source identity differs');require(g['source_start']<=a<b<=g['source_end'],'Provenance target escapes group');projection=parent.span_projection(data,g['source_unit'],a,b);require(projection['source_text']==record['target_source_text']and digest(projection['source_text'])==record['target_source_text_sha256'],'Provenance target text differs');record['target_projection']=projection;record['whole_group_original_sentence_certified']=False;record['independent_semantic_review']=False;record['independent_natural_observation_added']=False;links[g['example_id']].append(record)
 for r in rows:
  g=byid[r['example_id']];require(g['source_text']==r['source_text']and g['source_text_sha256']==r['source_text_sha256'],'Literary source text differs');role='literary_work_locator_with_version_qualification'
  if r['record_id']=='AS-LITERARY-20261029-006':role='fiction_variant_and_later_teaching_parallel'
  record=dict(example_id=r['example_id'],source_unit=r['source_unit'],state=r['state'],record_id=r['record_id'],role=role,located_author=r['located_author'],located_work=r['located_work'],evidence_kind=r['evidence_kind'],target_source_start=r['target_source_start'],target_source_end=r['target_source_end'],target_source_text=r['target_source_text'],target_source_text_sha256=r['target_source_text_sha256'],report_path=r['report_path'],report_sha256=r['report_sha256'],current_pagination_evidence=r['current_pagination_evidence'])
  bind(g,record,r['target_source_start'],r['target_source_end'])
 b=read(paths['brothers_summary']);require(b['record_id']=='AS-TEACHING-SUMMARY-20261029-001'and b['source_state_upgrades']==b['independent_expert_reviews']==b['new_direct_fiction_attributions']==0,'Summary certification differs');require(b['direct_transmission_established']is False and b['new_book_error_certified']is False and b['author_correction_applied']is False and b['story_mentioned']['exact_book_sentence_in_story_independently_verified']is False,'Summary cannot certify fiction wording or a correction');project=work.parents[2]
 for name,h in b['files'].items():
  f=(project/name).resolve();require(f.is_relative_to(work)and sha(f)==h,'Summary witness differs or escapes workspace')
 g=byid[b['example_id']];s=b['source_group_snapshot'];require(all(g[k]==s[k]for k in ['source_unit','state','source_start','source_end','source_text','source_text_sha256']),'Summary source binding differs');quote=b['book_russian_text'];a=g['source_start']+g['source_text'].index(quote);t=b['target_teaching_page'];ac=b['source_acquisition'];require(ac['complete_source_file_acquired']is False and ac['complete_source_file_sha256']is None and t['printed_page_visually_confirmed']is None and t['original_pdf_page']==80,'Partial acquisition scope differs');require(b['parallel_bibliography']['year']==1990 and b['parallel_bibliography']['edition']=='4-е, переработанное и дополненное','Teaching edition differs')
 f=(project/ac['derivative_path']).resolve();require(f.is_relative_to(work)and sha(f)==ac['derivative_sha256'],'Teaching derivative differs')
 with pymupdf.open(f)as pdf:
  require(len(pdf)==1,'Teaching derivative page count differs');text=' '.join(re.sub(r'(\w)-\s*\n\s*(\w)',r'\1\2',pdf[0].get_text()).split());require(digest(text)==t['normalized_page_sha256']and text[t['selected_sentence_start']:t['selected_sentence_end']]==t['selected_sentence']and text.index('Тогда старший сказал:')>t['selected_sentence_start'],'Teaching summary page replay differs')
 record=dict(example_id=b['example_id'],source_unit=b['source_unit'],state=b['state'],record_id=b['record_id'],role='scholarly_plot_summary_parallel_not_direct_fiction_quote',located_author='Е.М. Верещагин; В.Г. Костомаров',located_work=b['parallel_bibliography']['title'],story_mentioned=b['story_mentioned'],evidence_kind=b['parallel_relation'],target_source_start=a,target_source_end=a+len(quote),target_source_text=quote,target_source_text_sha256=digest(quote),report_path=paths['brothers_summary'].relative_to(work).as_posix(),report_sha256=sha(paths['brothers_summary']),current_pagination_evidence=None,original_teaching_pdf_page=80,printed_teaching_page=None,direct_transmission_established=False,complete_teaching_pdf_acquired=False)
 bind(g,record,a,a+len(quote));require(len(links)==15 and sum(len(v)for v in links.values())==15,'Provenance inventory differs');require(sum(g['example_id']in links for g in select(data['core']['rows']))==4 and sum(g['example_id']in links for g in select(data['core']['rows'],True))==11,'Provenance eligibility differs');data.update(current_profile_sha256=sha(profile),source_provenance=dict(links),literary_stats=stats,brothers_summary_sha256=sha(paths['brothers_summary']));return data

def citation(data,group,layer,include_candidates):
 row=parent.citation(data,group,layer,include_candidates);records=data['source_provenance'].get(group['example_id'],[]);row['source_provenance']=dict(status='target_scoped_evidence_available'if records else 'not_assessed_by_this_overlay',records=records,absence_is_not_confirmation=True,whole_group_original_sentence_certified=False,independent_natural_observation_added=False);return row

def main():
 p=argparse.ArgumentParser(description='全书查询003：原转录/候选与目标片段来源关系分别显示。');p.add_argument('command',choices=['stats','show','search']);p.add_argument('--profile',type=Path,default=DEFAULT);p.add_argument('--include-candidates',action='store_true');p.add_argument('--layer',choices=parent.base.LAYERS,default='current_corrected_candidate_text');p.add_argument('--id',action='append');p.add_argument('--term',action='append');p.add_argument('--match',choices=['substring','cyrillic_form'],default='substring');p.add_argument('--only-with-context',action='store_true');p.add_argument('--only-with-provenance',action='store_true');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=10);a=p.parse_args()
 if a.offset<0 or not 1<=a.limit<=100:p.error('offset must be nonnegative; limit must be 1-100')
 if a.command=='show'and(not a.id or any(not t.strip()for t in a.id)):p.error('show requires nonempty --id')
 if a.command=='search'and(not a.term or any(not t.strip()for t in a.term)):p.error('search requires nonempty --term')
 try:
  data=load(a.profile);eligible=select(data['core']['rows'],a.include_candidates);summaries={g['example_id']:parent.contexts(data,g,a.include_candidates)for g in eligible};selected=[g for g in eligible if(not a.only_with_context or any(summaries[g['example_id']][k]for k in ['scope_cue_records','unstarred_exact_fragments','book_marker_records']))and(not a.only_with_provenance or g['example_id']in data['source_provenance'])];value=dict(profile_sha256=data['current_profile_sha256'],frozen_source_groups=2178,eligible_groups=len(eligible),selected_groups=len(selected),groups_with_source_provenance=sum(g['example_id']in data['source_provenance']for g in selected),groups_with_scope_context=sum(summaries[g['example_id']]['scope_cue_records']>0 for g in selected),groups_with_unstarred_fragments=sum(summaries[g['example_id']]['unstarred_exact_fragments']>0 for g in selected),groups_with_book_markers=sum(summaries[g['example_id']]['book_marker_records']>0 for g in selected),selected_layer=a.layer,archived_provenance_groups=15,visible_literary_locators=sum(any(r['role']!='scholarly_plot_summary_parallel_not_direct_fiction_quote'for r in data['source_provenance'].get(g['example_id'],[]))for g in selected),source_state_upgrades=0,independent_expert_reviews=0,natural_frequency_assessed=False,warning_zh=WARNING)
  if a.command!='stats':
   if a.command=='show':chosen=[g for g in selected if g['example_id']in set(a.id)]
   else:
    found=search([dict(g,candidate_text=g[a.layer])for g in selected],a.term,'candidate_text',a.match);byid={g['example_id']:g for g in selected};chosen=[byid[g['example_id']]for g in found];value.update(query_terms=a.term,match_mode=a.match,search_scope='selected_group_text_only_not_provenance_or_context_notes')
   value.update(matching_groups=len(chosen),records=[citation(data,g,a.layer,a.include_candidates)for g in chosen[a.offset:a.offset+a.limit]])
   if a.command=='search':
    matches={g['example_id']:g['literal_matches']for g in found}
    for row in value['records']:row['literal_matches']=matches[row['example_id']]
 except(ValueError,KeyError,TypeError,OSError)as exc:p.exit(2,f'Research v3 verification failed: {exc}\n')
 print(json.dumps(value,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
