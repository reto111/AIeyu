"""Current research view over frozen groups, with explicit correction provenance."""
import argparse,collections,json
from pathlib import Path
from aspect_corpus_language_lookup import load as load_corpus
from aspect_corpus_search import select,search,local,sha
from aspect_judgment_scope_lookup import load as load_judgments,visible,digest,boundary
from aspect_attribution_lookup import load as load_attribution
from aspect_attribution_citation_bridge import derive

DEFAULT=Path(__file__).resolve().parents[1]/'data/processed/aspect_reference/research_query_profile_20261028_001.json'
LAYERS=['source_text','frozen_candidate_text','current_corrected_candidate_text']
KEYS={'catalog','judgment_manifest','attribution_overlay','primary_review','citation_bridge','claims','cards','work_locations','reuse_audit','reuse_review'}

def read(path):return json.loads(path.read_text('utf8'))

def load(profile):
    profile=profile.resolve();config=read(profile)
    if set(config['inputs'])!=KEYS or config['independent_expert_reviews']!=0 or config['natural_frequency_assessed'] or config['source_state_upgrades'] or config['pending_name_candidates_applied'] or config['current_layer']!='frozen_candidate002_plus_two_confirmed_platonov_attribution_corrections':raise ValueError('Current query profile scope differs')
    paths={}
    for key,pin in config['inputs'].items():
        path=local(profile.parent,pin['path'])
        if sha(path)!=pin['sha256']:raise ValueError('Current query input hash differs: '+key)
        paths[key]=path
    parent=paths['judgment_manifest'].parent
    if paths['primary_review']!=paths['attribution_overlay'].parent/'primary_review.json':raise ValueError('Current attribution review path differs')
    rows,_,_=load_corpus(paths['catalog']);events,paragraphs,groups,links,units=load_judgments(parent);corrections,_=load_attribution(parent,paths['attribution_overlay'])
    bridge=derive(parent,paths['attribution_overlay'],paths['claims'],paths['cards'])
    if read(paths['citation_bridge'])!=bridge:raise ValueError('Current citation bridge differs')
    byid={g['example_id']:g for g in groups}
    if {r['example_id']for r in rows}!=set(byid):raise ValueError('Current source inventory differs')
    for r in rows:
        if any(r[k]!=byid[r['example_id']][k]for k in ['source_unit','state','source_start','source_end','source_text_sha256','candidate_text_sha256']):raise ValueError('Current source edition differs')
    overlay=read(paths['attribution_overlay']);projected={g['example_id']:g for g in bridge['groups']};views=[]
    for r in rows:
        text=projected[r['example_id']]['projection']['corrected_candidate_text']if r['example_id']in projected else r['candidate_text']
        views.append(dict(r,frozen_candidate_text=r['candidate_text'],current_corrected_candidate_text=text))
    work=read(paths['work_locations'])
    if work['original_held_units_released'] or any(r['source_isolation_lifted']or r['state']!='withheld'for r in work['records']):raise ValueError('Unapproved located-work source release')
    if work['parent_manifest_sha256']!=sha(paths['judgment_manifest']):raise ValueError('Located-work parent edition differs')
    for record in work['records']:
        g=byid[record['example_id']]
        if record['source_unit']!=g['source_unit']or record['state']!=g['state']or record['book_group_sha256']!=g['source_text_sha256']:raise ValueError('Located-work source binding differs')
    reuse=read(paths['reuse_audit']);review=read(paths['reuse_review'])
    if review['audit_sha256']!=sha(paths['reuse_audit'])or reuse['catalog_sha256']!=sha(paths['catalog']):raise ValueError('Reuse source edition differs')
    if reuse['source_records_merged'] or reuse['source_state_upgrades'] or reuse['independent_expert_reviews'] or reuse['natural_frequency_assessed'] or review['source_state_upgrades'] or review['independent_expert_reviews']:raise ValueError('Unsupported reuse certification')
    for note in review['records']:
        if any(note[k]for k in ['automatic_source_merging_allowed','independent_natural_observation_count_inferred','shared_literary_source_certified','independent_expert_review']):raise ValueError('Unsupported reuse note certification')
    for key,row in review['group_contexts'].items():
        source=next(r for r in rows if r['example_id']==key)
        if row!=source:raise ValueError('Reuse source snapshot differs')
    return dict(profile_sha256=sha(profile),config=config,paths=paths,rows=views,events=events,paragraphs=paragraphs,links=links,units=units,corrections={r['example_id']:r for r in corrections},overlay=overlay,projected=projected,reuse=reuse,reuse_notes={r['text_sha256']:r for r in review['records']})

def supplements(data,row,include_candidates,details=False):
    key=row['example_id'];eligible_events={e['event_id']:e for e in visible(data['events'],include_candidates)};ls=[l for l in data['links']if l['example_id']==key and l['event_id']in eligible_events];scope='including_model_candidates'if include_candidates else'original_ready';clusters=[c for c in data['reuse']['reports'][scope]['candidate_text']['clusters']if any(o['example_id']==key for o in c['occurrences'])]
    result=dict(direct_attribution_correction=data['corrections'].get(key),same_unit_corrected_edition_binding_available=key in data['projected'],local_judgment_links=len(ls),local_judgment_inherited_by_entire_group=False,repeated_literal_keys=len(clusters),repetition_implies_same_meaning_or_independent_frequency=False)
    if details:
        result['judgment_contexts']=[dict(link=l,event=eligible_events[l['event_id']],source_paragraph=data['paragraphs'][eligible_events[l['event_id']]['residual_id']]['source_text'])for l in ls]
        result['literal_reuse']=[dict(text_sha256=c['text_sha256'],comparison_text=c['comparison_text'],other_visible_group_ids=sorted({o['example_id']for o in c['occurrences']if o['example_id']!=key}),note=data['reuse_notes'][c['text_sha256']]['note_zh'])for c in clusters]
    return result

def citation(data,row,layer,include_candidates):
    u=data['units'][row['source_unit']];p=data['projected'].get(row['example_id']);ca=boundary(row['source_start'],u['edits']);cb=boundary(row['source_end'],u['edits']);current=(p['projection']['corrected_candidate_start'],p['projection']['corrected_candidate_end'])if p else(ca,cb)
    return dict(example_id=row['example_id'],source_unit=row['source_unit'],state=row['state'],collection_kind=row['collection_kind'],selected_layer=layer,selected_text=row[layer],selected_text_sha256=digest(row[layer]),source_text=row['source_text'],frozen_candidate_text=row['frozen_candidate_text'],current_corrected_candidate_text=row['current_corrected_candidate_text'],source_start=row['source_start'],source_end=row['source_end'],frozen_candidate_start=ca,frozen_candidate_end=cb,current_corrected_candidate_start=current[0],current_corrected_candidate_end=current[1],page_evidence=row['page_evidence'],source_unit_sha256=u['source_unit_sha256'],frozen_candidate_unit_sha256=u['candidate_unit_sha256'],current_candidate_unit_sha256=(data['overlay']['source_units'][row['source_unit']]['corrected_candidate_unit_sha256']if p else u['candidate_unit_sha256']),supplements=supplements(data,row,include_candidates,True),offset_warning_zh='各版本字符坐标分别绑定其文本，均不是PDF字形坐标。教材例组可能含多句、词偶、比较、汉译和署名，局部判断不得继承到整组。')

def main():
    p=argparse.ArgumentParser(description='当前研究查询：冻结来源+已确认的两处署名修正；待核姓名建议不生效。');p.add_argument('command',choices=['stats','search','show']);p.add_argument('--profile',type=Path,default=DEFAULT);p.add_argument('--include-candidates',action='store_true');p.add_argument('--layer',choices=LAYERS,default='current_corrected_candidate_text');p.add_argument('--id',action='append');p.add_argument('--term',action='append');p.add_argument('--match',choices=['substring','cyrillic_form'],default='substring');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=10);args=p.parse_args()
    if args.offset<0 or not 1<=args.limit<=100:p.error('offset must be nonnegative; limit must be 1–100')
    data=load(args.profile);chosen=select(data['rows'],args.include_candidates);out=dict(profile_sha256=data['profile_sha256'],frozen_source_groups=len(data['rows']),eligible_groups=len(chosen),eligible_by_kind=dict(collections.Counter(r['collection_kind']for r in chosen)),selected_layer=args.layer,active_author_corrections_archived=2,active_author_corrections_visible=sum(r['example_id']in data['corrections']for r in chosen),pending_strekhnin_name_proposals_applied=False,source_state_upgrades=0,independent_expert_reviews=0,natural_frequency_assessed=False,scope_zh='当前层仅在旧候选002上追加已确认的两处普拉东诺夫署名修正；旧原文与候选都保留。Стрехнин原作定位仍待正文版本核对，不自动更名或释放。搜索为整组字面AND，命中数不是词频或独立自然观测数。')
    if args.command=='search':
        if not args.term:p.error('search requires --term')
        searchrows=[dict(r,candidate_text=r[args.layer])for r in chosen]
        try:found=search(searchrows,args.term,'candidate_text',args.match)
        except ValueError as e:p.error(str(e))
        byid={r['example_id']:r for r in chosen}
        for r in found:
            r['text_layer']=args.layer;r['selected_text_sha256']=digest(byid[r['example_id']][args.layer]);r['supplements']=supplements(data,byid[r['example_id']],args.include_candidates)
        out.update(matching_groups=len(found),query_terms=args.term,match_mode=args.match,records=found[args.offset:args.offset+args.limit])
    elif args.command=='show':
        if not args.id or any(not key.strip()for key in args.id):p.error('show requires nonempty --id')
        ids=set(args.id);found=[citation(data,r,args.layer,args.include_candidates)for r in chosen if r['example_id']in ids];out.update(matching_groups=len(found),records=found[args.offset:args.offset+args.limit])
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
