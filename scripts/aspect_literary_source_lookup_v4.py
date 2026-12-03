"""Read-only literary lookup with additional play and edition-specific novel evidence."""
import argparse,json,re
from pathlib import Path
import pymupdf
import aspect_literary_source_lookup_v3 as prior
import aspect_literary_text as normalizer
from aspect_literary_source_lookup import WORK,read,sha,digest,require,select
DEFAULT=WORK/'literary_locator_profile_20261029_004.json'
def load(profile=DEFAULT,work=WORK):
 work=Path(work).resolve();profile=Path(profile).resolve();require(profile.is_relative_to(work),'Profile escapes work');p=read(profile)
 require(p['schema']=='aspect_literary_locator_v4'and set(p['inputs'])=={'parent_profile','further_relations'},'Unsupported v4 profile');require(p['source_state_upgrades']==0 and p['independent_expert_reviews']==0 and p['natural_frequency_assessed']is False,'Certification overstatement');require(sha(Path(prior.__file__))==p['parent_reader_sha256']and sha(Path(normalizer.__file__))==p['normalizer_sha256'],'Reader dependency differs');paths={}
 for k,v in p['inputs'].items():
  f=(work/v['path']).resolve();require(f.is_relative_to(work)and sha(f)==v['sha256'],'Input differs');paths[k]=f
 rows,stats=prior.load(paths['parent_profile'],work);report=read(paths['further_relations']);project=work.parents[2]
 require(report['source_state_upgrades']==report['independent_expert_reviews']==report['new_book_errors']==0,'New relations cannot certify a book error, release or expert review')
 for name,h in report['files'].items():
  f=(project/name).resolve();require(f.is_relative_to(work)and sha(f)==h,'Further witness differs or escapes work')
 p3=read(paths['parent_profile']);p2=read(work/p3['inputs']['parent_profile']['path']);p1=read(work/p2['inputs']['parent_profile']['path']);archive=work/p1['inputs']['groups_archive']['path'];require(sha(archive)==report['citation_archive_sha256'],'Citation archive differs');groups={r['example_id']:r for r in map(json.loads,archive.read_text('utf8').splitlines())};units=read(work/p1['inputs']['source_units']['path']);overlay=read(work/p1['inputs']['author_overlay']['path'])
 require(len(report['records'])==2,'Further relation count differs')
 for r in report['records']:
  require(r['example_id']in groups and r['example_id']not in {x['example_id']for x in rows},'Duplicate or unknown target');g=groups[r['example_id']];require(r['source_group_snapshot']==g and r['source_unit']==g['source_unit']and r['state']==g['state'],'Source group binding differs');require(r['source_state_upgrade']is False and r['independent_semantic_review']is False,'New group semantic certification');u=units[g['source_unit']];current=overlay['source_units'].get(g['source_unit'],u)
  for text,start,end,full,pin in [('source_text','source_start','source_end',u['source_text'],'source_unit_sha256'),('frozen_candidate_text','frozen_candidate_start','frozen_candidate_end',u['candidate_text'],'frozen_candidate_unit_sha256'),('current_corrected_candidate_text','current_corrected_candidate_start','current_corrected_candidate_end',current.get('corrected_candidate_text',u['candidate_text']),'current_candidate_unit_sha256')]:require(0<=g[start]<g[end]<=len(full)and full[g[start]:g[end]]==g[text]and digest(g[text])==g[text+'_sha256']and digest(full)==g[pin],'Group text projection differs')
  a,b=r['target_source_start'],r['target_source_end'];require(g['source_start']<=a<b<=g['source_end']and u['source_text'][a:b]==r['target_source_text']and digest(r['target_source_text'])==r['target_source_text_sha256'],'Target source span differs');w=r.get('electronic_witness')or r['earlier_electronic_witness'];f=(project/w['path']).resolve();require(f.is_relative_to(work)and sha(f)==w['sha256'],'Electronic witness differs');text,_=normalizer.visible(f,w['encoding']);require(text[w['normalized_target_start']:w['normalized_target_end']]==w['normalized_target_text'],'Electronic target differs');scan=r['print_witness'];f=(project/scan['path']).resolve();require(f.is_relative_to(work)and sha(f)==scan['sha256'],'Print witness differs')
  with pymupdf.open(f)as pdf:
   if r['record_id']=='AS-LITERARY-20261029-007':
    require(r['located_work']=='Насильники (Лентяй)'and r['act']=='I'and r['speaker']=='Нил'and scan['pdf_pages']==[12,13]and scan['printed_pages']==['9','10']and scan['year']==1960,'Play context differs');require(w['full_selected_sentence']in text and 'хоть и сидит'in ' '.join(pdf[11].get_text().split())and 'он - головы не повернет'in ' '.join(pdf[12].get_text().split()),'Play print clause replay differs');require('хоть и сидит он'in w['normalized_target_text'],'Play electronic target differs')
   elif r['record_id']=='AS-LITERARY-20261029-008':
    require(r['located_work']=='Аэлита'and r['chapter']=='На лестнице'and scan['pdf_page']==598 and scan['printed_page']=='595'and scan['year']==1958,'Novel edition mapping differs');pt=' '.join(pdf[597].get_text().split());require('Поляна полого спускалась к роще,'in pt and 'опускалась'in w['normalized_target_text']and r['target_source_text']=='Поляна полого спускалась к роще.','Edition distinction differs')
   else:raise ValueError('Unsupported further relation')
  row=dict(g);row.update(record_id=r['record_id'],located_author=r['located_author'],located_work=r['located_work'],evidence_kind=r['evidence_kind'],report_path=paths['further_relations'].relative_to(work).as_posix(),report_sha256=sha(paths['further_relations']),source_report_snapshot=r,current_pagination_evidence=None,source_isolation_lifted=False,whole_group_acceptability_certified=False,independent_natural_event_count_added=0,target_source_start=a,target_source_end=b,target_source_text=r['target_source_text'],target_source_text_sha256=r['target_source_text_sha256'],target_scope='selected_source_span_not_automatic_whole_group_attribution');rows.append(row)
 require(len(rows)==len({r['example_id']for r in rows})==14 and len(select(rows))==3 and len(select(rows,True))==10 and sum(r['state']=='withheld'for r in rows)==4,'Current visibility differs');stats.update(archived_located_groups=14,default_visible_groups=3,explicit_visible_groups=10,withheld_groups=4,located_works=len({r['located_work']for r in rows}),source_group_layer_slices_replayed=42,further_electronic_target_replays=2,further_print_target_replays=2,new_expert_results=0);return rows,stats

def main():
 p=argparse.ArgumentParser(description='14组原作回查：目标片段、教学平行、戏剧节引与版本差异。');p.add_argument('command',choices=['stats','show','search']);p.add_argument('--profile',type=Path,default=DEFAULT);p.add_argument('--work-root',type=Path,default=WORK);p.add_argument('--include-candidates',action='store_true');p.add_argument('--id');p.add_argument('--term',action='append');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=10);a=p.parse_args()
 if a.offset<0 or not 1<=a.limit<=100:p.error('offset must be nonnegative; limit must be 1-100')
 if a.command=='show'and not a.id:p.error('show requires --id')
 if a.command=='search'and(not a.term or any(not t.strip()for t in a.term)):p.error('search requires nonempty --term')
 try:
  rows,stats=load(a.profile,a.work_root);chosen=select(rows,a.include_candidates);out=dict(stats,visible_groups=len(chosen),warning_zh='对应教材目标片段与指定版本；早期电子本差异不自动修订后期版，教学平行不证明传承。无专家标签或自然频率。')
  if a.command!='stats':
   if a.command=='show':chosen=[r for r in chosen if r['example_id']==a.id]
   else:chosen=[r for r in chosen if all(t.casefold()in '\n'.join([r['located_author'],r['located_work'],r['target_source_text']]).casefold()for t in a.term)]
   out.update(matching_groups=len(chosen),records=chosen[a.offset:a.offset+a.limit])
 except(ValueError,KeyError,TypeError,OSError)as exc:p.exit(2,f'Literary locator v4 verification failed: {exc}\n')
 print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
