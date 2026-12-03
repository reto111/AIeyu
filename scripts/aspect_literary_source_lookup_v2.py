"""Extend the frozen eight-group literary reader with three scoped quotation relations."""
import argparse,json
from pathlib import Path
import aspect_literary_source_lookup as parent
import aspect_literary_text as text_normalizer
from aspect_literary_text import visible

WORK=parent.WORK
DEFAULT=WORK/'literary_locator_profile_20261029_002.json'

def load(profile=DEFAULT,work=WORK):
 work=Path(work).resolve();profile=Path(profile).resolve();parent.require(profile.is_relative_to(work),'Profile escapes work root');config=parent.read(profile)
 parent.require(config['schema']=='aspect_literary_locator_v2'and set(config['inputs'])=={'parent_profile','additional_relations'},'Unsupported literary v2 profile')
 parent.require(config['source_state_upgrades']==0 and config['independent_expert_reviews']==0 and config['natural_frequency_assessed']is False,'Unsupported literary v2 certification')
 parent.require(parent.sha(Path(parent.__file__))==config['parent_reader_sha256'],'Parent reader edition differs')
 parent.require(parent.sha(Path(text_normalizer.__file__))==config['text_normalizer_sha256'],'Text normalizer edition differs')
 paths={}
 for key,pin in config['inputs'].items():
  p=(work/pin['path']).resolve();parent.require(p.is_relative_to(work),'Input escapes work root');parent.require(parent.sha(p)==pin['sha256'],'Input fingerprint differs: '+key);paths[key]=p
 rows,stats=parent.load(paths['parent_profile'],work);pc=parent.read(paths['parent_profile']);groupspath=work/pc['inputs']['groups_archive']['path'];groups={r['example_id']:r for r in map(json.loads,groupspath.read_text('utf8').splitlines())};units=parent.read(work/pc['inputs']['source_units']['path']);overlay=parent.read(work/pc['inputs']['author_overlay']['path']);extra=parent.read(paths['additional_relations'])
 parent.require(extra['schema']=='aspect_literary_additional_relations_v1'and len(extra['records'])==3 and extra['source_state_upgrades']==0 and extra['independent_expert_reviews']==0 and extra['natural_frequency_assessed']is False,'Additional locator scope differs')
 for name,h in extra['files'].items():
  p=(work.parents[2]/name).resolve();parent.require(p.is_relative_to(work),'Additional witness escapes work root');parent.require(parent.sha(p)==h,'Additional witness fingerprint differs')
 # Old selected targets are taken from their source reports, not inferred for all text inside the enclosing group.
 for row in rows:
  d=row['details']
  if 'author_overlay_record'in d:
   r=d['author_overlay_record'];a,b=r['source_start'],r['source_end'];text=r['source_text']
  else:
   text=d.get('book_russian_excerpt',d.get('book_russian_text',d.get('book_group_text')));parent.require(isinstance(text,str),'Missing existing locator target');at=row['source_text'].find(text);parent.require(at>=0,'Existing target not in group');a=row['source_start']+at;b=a+len(text)
  row.update(target_source_start=a,target_source_end=b,target_source_text=text,target_source_text_sha256=parent.digest(text),target_scope='selected_source_span_not_automatic_whole_group_attribution')
 for r in extra['records']:
  parent.require(r['example_id']in groups,'Additional locator references missing group');g=groups[r['example_id']];u=units[g['source_unit']];current=overlay['source_units'].get(g['source_unit'],u)
  parent.require(all(r[k]==g[k]for k in ['source_unit','state','source_start','source_end','source_text_sha256','source_unit_sha256']),'Additional group binding differs')
  for text,start,end,full,pin in [('source_text','source_start','source_end',u['source_text'],'source_unit_sha256'),('frozen_candidate_text','frozen_candidate_start','frozen_candidate_end',u['candidate_text'],'frozen_candidate_unit_sha256'),('current_corrected_candidate_text','current_corrected_candidate_start','current_corrected_candidate_end',current.get('corrected_candidate_text',u['candidate_text']),'current_candidate_unit_sha256')]:
   parent.require(0<=g[start]<g[end]<=len(full)and full[g[start]:g[end]]==g[text]and parent.digest(g[text])==g[text+'_sha256']and parent.digest(full)==g[pin],'Additional group text layer differs')
  a,b=r['book_component_start'],r['book_component_end'];text=r['book_russian_text'];parent.require(g['source_start']<=a<b<=g['source_end']and u['source_text'][a:b]==text,'Additional target span differs');parent.require(r['correction_applied']is False and r['book_error_certified']is False,'Additional relations cannot certify new book errors')
  witness=r['electronic_witness'];wp=(work.parents[2]/witness['path']).resolve();parent.require(wp.is_relative_to(work)and parent.sha(wp)==witness['sha256'],'Additional electronic witness differs');visible_text,_=visible(wp,witness['encoding']);parent.require(parent.digest(visible_text)==witness['normalized_text_sha256'],'Additional normalized witness differs');wa,wb=witness['sentence_start'],witness['sentence_end'];sentence=visible_text[wa:wb];parent.require(parent.digest(sentence)==witness['sentence_sha256']and len(sentence)==witness['sentence_codepoints'],'Additional witness sentence differs')
  if r['relation']=='contiguous_sentence_prefix_with_changed_terminal':
   parent.require(text.endswith('.')and sentence.startswith(text[:-1]+',')and len(sentence)>len(text),'Additional retained prefix differs')
  elif r['relation']=='subject_substitution_and_internal_abridgement':
   parent.require(text.startswith('Лошади ')and sentence.startswith('Они '),'Additional subject relation differs')
   for segment in r['retained_segments']:
    book_piece=u['source_text'][segment['book_start']:segment['book_end']];witness_piece=visible_text[segment['witness_start']:segment['witness_end']];parent.require(a<=segment['book_start']<segment['book_end']<=b and wa<=segment['witness_start']<segment['witness_end']<=wb and book_piece==witness_piece and parent.digest(book_piece)==segment['sha256'],'Additional retained segment differs')
   segs=r['retained_segments'];parent.require(len(segs)==2 and visible_text[segs[0]['witness_end']:segs[1]['witness_start']]==r['internal_witness_gap'],'Additional internal gap differs')
  elif r['relation']=='continuous_sentence_after_explicit_page_marker_omission_with_punctuation_and_case_variants':
   parent.require(text==sentence.replace('Чудо какая','Чудо, какая').replace('Француженке','француженке'),'Additional b-item sentence relation differs')
  else:raise ValueError('Unknown additional relation kind')
  row=dict(g);row.update(record_id=r['record_id'],located_author=r['author'],located_work=r['work'],evidence_kind=r['relation'],report_path=paths['additional_relations'].relative_to(work).as_posix(),report_sha256=parent.sha(paths['additional_relations']),details=r,source_isolation_lifted=False,whole_group_acceptability_certified=False,independent_natural_event_count_added=0,target_source_start=a,target_source_end=b,target_source_text=text,target_source_text_sha256=parent.digest(text),target_scope='selected_source_span_not_automatic_whole_group_attribution');rows.append(row)
 parent.require(len(rows)==len({r['example_id']for r in rows})==11,'Literary v2 union differs');parent.require(len(parent.select(rows))==2 and len(parent.select(rows,True))==7 and sum(r['state']=='withheld'for r in rows)==4,'Literary v2 eligibility differs')
 stats.update(archived_located_groups=11,default_visible_groups=2,explicit_visible_groups=7,withheld_groups=4,located_works=len({r['located_work']for r in rows}),additional_witness_file_pins_checked=len(extra['files']),source_group_layer_slices_replayed=33,additional_electronic_alignment_replays=3,search_scope='selected_book_target_text_plus_located_author_and_work');return rows,stats

def main():
 p=argparse.ArgumentParser(description='11组已定位引文；按对应片段检索，保留多作者组边界。');p.add_argument('command',choices=['stats','show','search']);p.add_argument('--profile',type=Path,default=DEFAULT);p.add_argument('--work-root',type=Path,default=WORK);p.add_argument('--include-candidates',action='store_true');p.add_argument('--id');p.add_argument('--term',action='append');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=10);a=p.parse_args()
 if a.offset<0 or not 1<=a.limit<=100:p.error('offset must be nonnegative; limit must be 1-100')
 if a.command=='show'and not a.id:p.error('show requires --id')
 if a.command=='search'and(not a.term or any(not t.strip()for t in a.term)):p.error('search requires nonempty --term')
 try:
  rows,stats=load(a.profile,a.work_root);chosen=parent.select(rows,a.include_candidates);out=dict(stats,visible_groups=len(chosen),warning_zh='作品对应只及target_source_text和其来源坐标；同组另一作者不继承该作品归属。按作者、作品及目标原转录检索，不检索原作全文，不测频率。')
  if a.command!='stats':
   if a.command=='show':chosen=[r for r in chosen if r['example_id']==a.id]
   else:chosen=[r for r in chosen if all(t.casefold()in '\n'.join([r['located_author'],r['located_work'],r['target_source_text']]).casefold()for t in a.term)]
   out.update(matching_groups=len(chosen),records=chosen[a.offset:a.offset+a.limit])
 except(ValueError,KeyError,TypeError,OSError)as exc:p.exit(2,f'Literary locator v2 verification failed: {exc}\n')
 print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
