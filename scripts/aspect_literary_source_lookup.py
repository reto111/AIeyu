"""Read the selected literary source locators without changing source states."""
import argparse,hashlib,json,sys
from pathlib import Path

WORK=Path(__file__).resolve().parents[1]/'data/processed/aspect_reference'
DEFAULT=WORK/'literary_locator_profile_20261029_001.json'
EXPECTED={'citation_manifest','groups_archive','source_units','author_overlay','primary_attribution','strekhnin_locator','rybakov_locator','tolstoy_relations'}

def read(p):return json.loads(Path(p).read_text('utf8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s.encode('utf8')).hexdigest()
def require(condition,message):
 if not condition:raise ValueError(message)

def load(profile=DEFAULT,work=WORK):
 work=Path(work).resolve();profile=Path(profile).resolve();require(profile.is_relative_to(work),'Profile escapes work root');p=read(profile)
 require(p.get('schema')=='aspect_literary_locator_v1'and set(p['inputs'])==EXPECTED,'Unsupported literary profile')
 require(p['source_state_upgrades']==0 and p['independent_expert_reviews']==0 and p['natural_frequency_assessed']is False,'Unsupported literary certification')
 paths={}
 for key,pin in p['inputs'].items():
  path=(work/pin['path']).resolve();require(path.is_relative_to(work),'Input escapes work root');require(sha(path)==pin['sha256'],'Input fingerprint differs: '+key);paths[key]=path
 sources={k:read(v)for k,v in paths.items()if k!='groups_archive'};rows=[json.loads(l)for l in paths['groups_archive'].read_text('utf8').splitlines()];groups={r['example_id']:r for r in rows};require(len(groups)==len(rows)==2178,'Group archive inventory differs')
 manifest=sources['citation_manifest'];require(manifest['files']['groups_archive.jsonl']==sha(paths['groups_archive']),'Archive not bound to snapshot');require(manifest['files']['scope_union/parent/source_units.json']==sha(paths['source_units']),'Unit edition not bound to snapshot');require(manifest['files']['attribution/overlay.json']==sha(paths['author_overlay']),'Author overlay not bound to snapshot')
 units=sources['source_units'];reportfiles=0
 def pinned_project_file(path,expected):
  nonlocal reportfiles
  q=(work.parents[2]/path).resolve();require(q.is_relative_to(work),'Witness escapes work root');require(sha(q)==expected,'Witness fingerprint differs: '+path);reportfiles+=1
 primary=sources['primary_attribution'];overlay=sources['author_overlay'];strek=sources['strekhnin_locator'];ryba=sources['rybakov_locator'];tol=sources['tolstoy_relations']
 require(primary['independent_expert_reviews']==overlay['independent_expert_reviews']==strek['independent_expert_reviews']==ryba['independent_expert_reviews']==tol['independent_expert_reviews']==0,'Literary reports cannot certify expert results')
 require(primary['source_state_upgrades']==overlay['source_state_upgrades']==ryba['source_state_upgrades']==tol['source_state_upgrades']==0 and strek['original_held_units_released']==0,'Literary source isolation changed')
 require(primary['natural_corpus_counts_computed']is False and strek['natural_frequency_assessed']is False and ryba['natural_frequency_assessed']is False and tol['natural_frequency_assessed']is False,'Literary reports cannot certify natural frequency')
 require(overlay['primary_review_sha256']==sha(paths['primary_attribution']),'Author review edition differs')
 for witness in primary['primary_witnesses']:pinned_project_file(witness['path'],witness['sha256'])
 # The download path is named explicitly because the original locator records an URL and archive member, not a filesystem path.
 pinned_project_file('data/processed/aspect_reference/external_evidence/strekhnin_vyhodim_1978_20261028.fb2.zip',strek['download_zip_sha256'])
 pinned_project_file(ryba['electronic_witness']['path'],ryba['electronic_witness']['sha256'])
 for name,h in tol['files'].items():pinned_project_file(name,h)
 result=[]
 def base(key,record_id,author,work_title,kind,report_key,details):
  require(key in groups,'Locator references missing source group');g=groups[key];unit=units[g['source_unit']];a,b=g['source_start'],g['source_end'];require(unit['state']==g['state']and unit['source_text'][a:b]==g['source_text']and digest(g['source_text'])==g['source_text_sha256']and digest(unit['source_text'])==g['source_unit_sha256'],'Locator group source projection differs')
  require(g['source_end']-g['source_start']==len(g['source_text']),'Locator source length differs')
  current=overlay['source_units'].get(g['source_unit'],unit)
  for text,start,end,full,pin in [('frozen_candidate_text','frozen_candidate_start','frozen_candidate_end',unit['candidate_text'],'frozen_candidate_unit_sha256'),('current_corrected_candidate_text','current_corrected_candidate_start','current_corrected_candidate_end',current.get('corrected_candidate_text',unit['candidate_text']),'current_candidate_unit_sha256')]:
   require(0<=g[start]<g[end]<=len(full)and full[g[start]:g[end]]==g[text]and digest(g[text])==g[text+'_sha256']and digest(full)==g[pin],'Locator candidate projection differs')
  row=dict(g)
  row.update(record_id=record_id,located_author=author,located_work=work_title,evidence_kind=kind,report_path=paths[report_key].relative_to(work).as_posix(),report_sha256=sha(paths[report_key]),details=details,source_isolation_lifted=False,whole_group_acceptability_certified=False,independent_natural_event_count_added=0);result.append(row);return g
 require(len(overlay['records'])==len(primary['book_locations'])==2,'Author record scope differs')
 require({r['example_id']for r in overlay['records']}=={r['example_id']for r in primary['book_locations']},'Author group set differs')
 for r in overlay['records']:
  require(r['source_isolation_lifted']is False and r['independent_expert_review']is False,'Author record certification differs')
  g=base(r['example_id'],r['record_id'],primary['author_attribution'],primary['work'],'author_attribution_and_clause_locator_not_whole_sentence_identity','primary_attribution',dict(author_overlay_record=r,primary_witnesses=primary['primary_witnesses'],limitations_zh=primary['limitations_zh']))
  require(r['source_unit']==g['source_unit']and r['state']==g['state']and g['source_start']<=r['source_start']<r['source_end']<=g['source_end'],'Author target outside group');require(units[g['source_unit']]['source_text'][r['source_start']:r['source_end']]==r['source_text']and digest(r['source_text'])==r['source_text_sha256'],'Author target text differs')
 require(len(strek['records'])==3,'Strekhnin record scope differs')
 for n,r in enumerate(strek['records'],1):
  g=base(r['example_id'],f'AS-STREKHNIN-LOCATOR-{n:03}',strek['author'],strek['book_title'],'electronic_body_locator_title_image_not_original_print_body','strekhnin_locator',r)
  require(r['state']==g['state']and r['source_unit']==g['source_unit']and r['source_start']==g['source_start']and r['source_end']==g['source_end']and r['book_group_sha256']==g['source_text_sha256']and r['book_group_text']==g['source_text'],'Strekhnin binding differs');require(r['source_isolation_lifted']is False and r['exact_original_print_body_page_checked']is False,'Strekhnin print evidence overstated')
 g=base(ryba['example_id'],'AS-RYBAKOV-LOCATOR-001',ryba['book_author'],ryba['work'],'noncontiguous_excerpt_relative_to_one_electronic_witness','rybakov_locator',ryba)
 require(ryba['state']==g['state']and ryba['source_unit']==g['source_unit']and ryba['book_group_sha256']==g['source_text_sha256']and ryba['book_source_unit_sha256']==g['source_unit_sha256'],'Rybakov binding differs');require(ryba['primary_original_print_body_pages_read']==0 and ryba['single_contiguous_verbatim_original_sentence']is False,'Rybakov evidence scope overstated')
 require(len(tol['records'])==2,'Tolstoy record scope differs')
 for r in tol['records']:
  g=base(r['example_id'],r['record_id'],r['author'],r['work'],r['relation'],'tolstoy_relations',r)
  require(all(r[k]==g[k]for k in ['source_unit','state','source_start','source_end','source_text_sha256','source_unit_sha256']),'Tolstoy binding differs');require(r['correction_applied']is False and r['book_error_certified']is False,'Tolstoy comparison cannot certify a book error')
 require(len(result)==len({r['example_id']for r in result})==8,'Literary locator union differs')
 require(sum(r['state']=='original_source_ready'for r in result)==2 and sum(r['state']=='model_editorial_candidate'for r in result)==2 and sum(r['state']=='withheld'for r in result)==4,'Literary locator eligibility differs')
 return result,dict(archived_located_groups=8,default_visible_groups=2,explicit_visible_groups=4,withheld_groups=4,witness_file_pins_checked=reportfiles,source_state_upgrades=0,independent_expert_reviews=0,natural_frequency_assessed=False)

def select(rows,include=False):return [r for r in rows if r['state']=='original_source_ready'or(include and r['state']=='model_editorial_candidate')]

def main():
 parser=argparse.ArgumentParser(description='已定位文学引例回查；不查询隔离正文，不推断独立自然频次。');parser.add_argument('command',choices=['stats','show','search']);parser.add_argument('--profile',type=Path,default=DEFAULT);parser.add_argument('--work-root',type=Path,default=WORK);parser.add_argument('--include-candidates',action='store_true');parser.add_argument('--id');parser.add_argument('--term',action='append');parser.add_argument('--offset',type=int,default=0);parser.add_argument('--limit',type=int,default=10);args=parser.parse_args()
 if args.offset<0 or not 1<=args.limit<=100:parser.error('offset must be nonnegative; limit must be 1-100')
 if args.command=='show'and not args.id:parser.error('show requires --id')
 if args.command=='search'and(not args.term or any(not t.strip()for t in args.term)):parser.error('search requires nonempty --term')
 try:
  rows,stats=load(args.profile,args.work_root);chosen=select(rows,args.include_candidates);out=dict(stats,visible_groups=len(chosen),warning_zh='只覆盖8个已定位教材来源组；既有转引、原印扫描、电子排印和电子正文证据分别保存。此处搜索作者、作品名与原转录，不是自然语料词频或完整原作句认证。')
  if args.command!='stats':
   if args.command=='show':chosen=[r for r in chosen if r['example_id']==args.id]
   else:chosen=[r for r in chosen if all(t.casefold()in '\n'.join([str(r['located_author']),r['located_work'],r['source_text']]).casefold()for t in args.term)]
   out.update(matching_groups=len(chosen),records=chosen[args.offset:args.offset+args.limit])
 except(ValueError,KeyError,TypeError,OSError)as exc:parser.exit(2,f'Literary locator verification failed: {exc}\n')
 print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
