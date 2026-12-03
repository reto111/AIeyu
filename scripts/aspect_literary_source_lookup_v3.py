"""Current literary locators: retain frozen reports, attach later teaching and print evidence."""
import argparse,json,re
from pathlib import Path
import aspect_literary_source_lookup_v2 as prior
import aspect_literary_text as text_normalizer
from aspect_literary_source_lookup import WORK,read,sha,digest,require,select

DEFAULT=WORK/'literary_locator_profile_20261029_003.json'

def load(profile=DEFAULT,work=WORK):
 work=Path(work).resolve();profile=Path(profile).resolve();require(profile.is_relative_to(work),'Profile escapes work root');p=read(profile)
 require(p['schema']=='aspect_literary_locator_v3'and set(p['inputs'])=={'parent_profile','remaining_source_audit','original_pagination'},'Unsupported literary v3 profile');require(p['source_state_upgrades']==0 and p['independent_expert_reviews']==0 and p['natural_frequency_assessed']is False,'Unsupported literary v3 certification');require(sha(Path(prior.__file__))==p['parent_reader_sha256'],'Literary parent reader differs')
 paths={}
 for key,pin in p['inputs'].items():
  path=(work/pin['path']).resolve();require(path.is_relative_to(work),'Input escapes work root');require(sha(path)==pin['sha256'],'Literary v3 input fingerprint differs: '+key);paths[key]=path
 rows,stats=prior.load(paths['parent_profile'],work);audit=read(paths['remaining_source_audit']);pagination=read(paths['original_pagination']);project=work.parents[2]
 for report in [audit,pagination]:
  require(report['source_state_upgrades']==0 and report['independent_expert_reviews']==0 and report['natural_frequency_assessed']is False,'New literary evidence cannot certify experts or frequency')
  for name,h in report['files'].items():
   path=(project/name).resolve();require(path.is_relative_to(work)or path==Path(text_normalizer.__file__).resolve(),'Literary evidence escapes allowed roots');require(sha(path)==h,'New literary witness fingerprint differs')
 pc=read(paths['parent_profile']);baseprofile=read(work/pc['inputs']['parent_profile']['path']);groupspath=work/baseprofile['inputs']['groups_archive']['path'];groups={r['example_id']:r for r in map(json.loads,groupspath.read_text('utf8').splitlines())};units=read(work/baseprofile['inputs']['source_units']['path']);overlay=read(work/baseprofile['inputs']['author_overlay']['path'])
 r=audit['new_relation'];require(r['relation']=='differs_from_selected_fiction_electronic_witness_and_matches_later_teaching_reader'and r['book_error_certified']is False and r['correction_applied']is False and r['modality_construction_difference']['semantic_equivalence_independently_assessed']is False,'Teaching parallel cannot certify a book error or semantic gold')
 require(r['example_id']in groups and r['example_id']not in {x['example_id']for x in rows},'New teaching relation group differs');g=groups[r['example_id']];u=units[g['source_unit']];current=overlay['source_units'].get(g['source_unit'],u)
 require(all(r[k]==g[k]for k in ['source_unit','state','source_start','source_end','source_text_sha256','source_unit_sha256']),'Teaching relation source binding differs')
 for text,start,end,full,pin in [('source_text','source_start','source_end',u['source_text'],'source_unit_sha256'),('frozen_candidate_text','frozen_candidate_start','frozen_candidate_end',u['candidate_text'],'frozen_candidate_unit_sha256'),('current_corrected_candidate_text','current_corrected_candidate_start','current_corrected_candidate_end',current.get('corrected_candidate_text',u['candidate_text']),'current_candidate_unit_sha256')]:require(0<=g[start]<g[end]<=len(full)and full[g[start]:g[end]]==g[text]and digest(g[text])==g[text+'_sha256']and digest(full)==g[pin],'Teaching group text projection differs')
 a,b=r['book_component_start'],r['book_component_end'];book=r['book_russian_text'];require(g['source_start']<=a<b<=g['source_end']and u['source_text'][a:b]==book,'Teaching target span differs')
 witness=r['fiction_witness'];path=(project/witness['path']).resolve();require(path.is_relative_to(work)and sha(path)==witness['sha256'],'Fiction witness differs');text,_=text_normalizer.visible(path);wa,wb=witness['sentence_start'],witness['sentence_end'];sentence=text[wa:wb];require(digest(text)==witness['normalized_text_sha256']and digest(sentence)==witness['sentence_sha256']and sentence==witness['sentence']and book not in text,'Fiction variant relation differs');require(sentence.startswith(book.split('что ',1)[0]+'что ')and 'Русский характер'in text[:300],'Fiction work target prefix differs')
 teaching=r['teaching_parallel'];path=(project/teaching['path']).resolve();require(path.is_relative_to(work)and sha(path)==teaching['sha256'],'Teaching PDF differs')
 import pymupdf
 with pymupdf.open(path)as pdf:
  page=re.sub(r'\s+',' ',pdf[teaching['pdf_page']-1].get_text());metadata=pdf[teaching['metadata_pdf_page']-1].get_text();require(digest(page)==teaching['normalized_page_sha256']and page[teaching['sentence_start']:teaching['sentence_end']]==book and digest(book)==teaching['sentence_sha256'],'Teaching parallel sentence differs');require(teaching['copyright_year']==2005 and '2005'in metadata and teaching['approval_protocol_date']=='2003-10-24'and'2003'in metadata and teaching['direct_transmission_to_or_from_book_established']is False,'Teaching chronology or transmission overstated')
 row=dict(g);row.update(record_id=r['record_id'],located_author=r['author'],located_work=r['work'],evidence_kind=r['relation'],report_path=paths['remaining_source_audit'].relative_to(work).as_posix(),report_sha256=sha(paths['remaining_source_audit']),details=r,source_isolation_lifted=False,whole_group_acceptability_certified=False,independent_natural_event_count_added=0,target_source_start=a,target_source_end=b,target_source_text=book,target_source_text_sha256=digest(book),target_scope='selected_source_span_not_automatic_whole_group_attribution',current_relation_status='book_form_matches_later_teaching_parallel_differs_from_selected_fiction_witness');rows.append(row)
 selected=next((x for x in rows if x['example_id']==pagination['example_id']),None);require(selected is not None and all(selected[k]==pagination[k]for k in ['source_unit','state','source_unit_sha256','source_text_sha256']),'Original pagination source binding differs');require(pagination['current_status']=='book_citation_confirmed_by_original_print_scan'and pagination['book_cited_grammar_page']=='612'and '1980:612'in selected['source_text'],'Original printed page claim differs')
 scan=pagination['original_scan'];require(scan['target_djvu_page']==612 and scan['target_printed_page']=='612'and scan['section']=='1452'and scan['djvu_pages']==784 and scan['body_image_actually_viewed']is True,'Original print evidence scope differs');scanpath=(project/scan['path']).resolve();require(scanpath.is_relative_to(work)and scanpath.read_bytes()[:8]==b'AT&TFORM'and scanpath.stat().st_size==scan['bytes']==15987996 and sha(scanpath)==scan['sha256'],'Original DjVu identity differs');require(pagination['electronic_retypeset_mapping']['internal_page']=='610'and pagination['electronic_retypeset_mapping']['pdf_page']==613 and pagination['electronic_retypeset_mapping']['constant_offset_for_other_sections_inferred']is False,'Local retypeset mapping differs')
 for item in rows:item['source_report_snapshot']=item.pop('details');item['current_pagination_evidence']=None
 selected['current_pagination_evidence']=dict(status=pagination['current_status'],original_printed_page='612',original_djvu_page=612,section='1452',retypeset_internal_page='610',retypeset_pdf_page=613,report_path=paths['original_pagination'].relative_to(work).as_posix(),report_sha256=sha(paths['original_pagination']),historical_unresolved_field_in_source_report_retained=True)
 require(len(rows)==len({x['example_id']for x in rows})==12 and len(select(rows))==2 and len(select(rows,True))==8 and sum(x['state']=='withheld'for x in rows)==4,'Literary v3 eligibility differs');require(audit['short_phrase_control']['example_id']not in {x['example_id']for x in rows},'Short phrase control cannot become a work attribution')
 stats.update(archived_located_groups=12,default_visible_groups=2,explicit_visible_groups=8,withheld_groups=4,located_works=len({x['located_work']for x in rows}),source_group_layer_slices_replayed=36,teaching_parallel_sentence_replays=1,fiction_variant_sentence_replays=1,original_print_pagination_updates_attached=1,new_expert_results=0);return rows,stats

def main():
 p=argparse.ArgumentParser(description='当前12组原作回查：精确片段、教学平行与原印分页。');p.add_argument('command',choices=['stats','show','search']);p.add_argument('--profile',type=Path,default=DEFAULT);p.add_argument('--work-root',type=Path,default=WORK);p.add_argument('--include-candidates',action='store_true');p.add_argument('--id');p.add_argument('--term',action='append');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=10);a=p.parse_args()
 if a.offset<0 or not 1<=a.limit<=100:p.error('offset must be nonnegative; limit must be 1-100')
 if a.command=='show'and not a.id:p.error('show requires --id')
 if a.command=='search'and(not a.term or any(not t.strip()for t in a.term)):p.error('search requires nonempty --term')
 try:
  rows,stats=load(a.profile,a.work_root);chosen=select(rows,a.include_candidates);out=dict(stats,visible_groups=len(chosen),warning_zh='按对应教材片段检索；source_report_snapshot保留原报告时点，current_pagination_evidence给追加原印结论。教学平行不证明直接传承；不测自然频率，不认证整组可接受性。')
  if a.command!='stats':
   if a.command=='show':chosen=[r for r in chosen if r['example_id']==a.id]
   else:chosen=[r for r in chosen if all(t.casefold()in '\n'.join([r['located_author'],r['located_work'],r['target_source_text']]).casefold()for t in a.term)]
   out.update(matching_groups=len(chosen),records=chosen[a.offset:a.offset+a.limit])
 except(ValueError,KeyError,TypeError,OSError)as exc:p.exit(2,f'Literary locator v3 verification failed: {exc}\n')
 print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
