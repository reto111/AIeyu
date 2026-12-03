"""Attach book-marker scope notes to existing corpus citations by stable source ID."""
import argparse,collections,json
from pathlib import Path
from aspect_corpus_language_lookup import load as load_corpus,show
from aspect_corpus_search import select as select_corpus,search,sha
from aspect_book_marker_lookup import boundary,load as load_markers,read,select as select_markers

HERE=Path(__file__).resolve().parent
WORK=HERE.parent/'data/processed/aspect_reference'

def join_markers(groups,markers,units):
    byid={r['example_id']:r for r in groups};joined=collections.defaultdict(list)
    for marker in markers:
        for example_id in marker['example_ids']:
            if example_id not in byid:raise ValueError('Marker refers to missing corpus ID')
            group=byid[example_id]
            if group['state']!=marker['state']or group['source_unit']!=marker['source_code']:raise ValueError('Marker/corpus source state or unit differs')
            if not group['source_start']<=marker['source_start']<marker['source_end']<=group['source_end']:raise ValueError('Marker lies outside corpus group')
            a=marker['source_start']-group['source_start'];b=marker['source_end']-group['source_start']
            if group['source_text'][a:b]!=marker['source_text']:raise ValueError('Marker/corpus source text differs')
            unit=units[group['source_unit']];left=group['source_start'];right=group['source_end']
            if unit['source_text'][left:right]!=group['source_text']or unit['candidate_text'][boundary(left,unit['edits']):boundary(right,unit['edits'])]!=group['candidate_text']:raise ValueError('Marker/corpus unit version differs')
            joined[example_id].append(marker)
    return dict(joined)

def load(catalog,sidecar):
    groups,pins,annotations=load_corpus(catalog);markers,contexts,scope=load_markers(sidecar)
    parent=read(sidecar/'parent_manifest.json');units=read(sidecar/'source_units.json');catalog_data=read(catalog)
    candidate=[p['manifest_sha256']for p in catalog_data['packages']if p['key']=='theory_candidate']
    if candidate!=[parent['source_candidate_manifest_sha256']]:raise ValueError('Marker/corpus candidate edition differs')
    joined=join_markers(groups,markers,units)
    return groups,pins,annotations,markers,contexts,scope,joined

def main():
    parser=argparse.ArgumentParser(description='教材例组查询按来源ID附加标记范围；无标记记录不等于正例。')
    parser.add_argument('command',choices=['stats','search','show']);parser.add_argument('--catalog',type=Path,default=WORK/'research_catalog_20261026_004.json');parser.add_argument('--markers',type=Path,default=WORK/'research_exports/aspect_book_marker_support_20261027_001');parser.add_argument('--include-candidates',action='store_true');parser.add_argument('--id',action='append');parser.add_argument('--term',action='append');parser.add_argument('--layer',choices=['source_text','candidate_text'],default='candidate_text');parser.add_argument('--match',choices=['substring','cyrillic_form'],default='substring');parser.add_argument('--only-marked',action='store_true');parser.add_argument('--offset',type=int,default=0);parser.add_argument('--limit',type=int,default=10);args=parser.parse_args()
    if args.offset<0 or not 1<=args.limit<=100:parser.error('offset must be nonnegative; limit must be 1–100')
    groups,pins,annotations,markers,contexts,scope,joined=load(args.catalog,args.markers)
    base=select_corpus(groups,args.include_candidates);visible={r['record_id']for r in select_markers(markers,args.include_candidates)}
    attached={key:[r for r in values if r['record_id']in visible]for key,values in joined.items()};selected=[g for g in base if not args.only_marked or attached.get(g['example_id'])]
    result=dict(corpus_catalog_sha256=sha(args.catalog),marker_manifest_sha256=sha(args.markers/'manifest.json'),include_candidates=args.include_candidates,base_eligible_groups=len(base),selected_groups=len(selected),only_marked=args.only_marked,groups_with_marker_sidecar=sum(bool(attached.get(g['example_id']))for g in selected),attached_marker_records=sum(len(attached.get(g['example_id'],[]))for g in selected),marker_frozen_scope=scope,counts_are_distinct_group_ids=True,natural_corpus_frequency_assessed=False,independent_acceptability_assessed=False,unmarked_status_zh='没有当前侧表记录不表示可接受或可用于自然频率；当前侧表仅核固定星号与前置问号范围。')
    if args.command!='stats':
        if args.command=='show':
            if not args.id:parser.error('show requires --id')
            citations=show(selected,annotations,args.id,args.layer)
        else:
            if not args.term:parser.error('search requires --term')
            try:matches=search(selected,args.term,args.layer,args.match)
            except ValueError as error:parser.error(str(error))
            byid={r['example_id']:r for r in show(selected,annotations,[r['example_id']for r in matches],args.layer)}if matches else{}
            citations=[byid[r['example_id']]for r in matches]
            result.update(query_terms=args.term,text_scope='existing_corpus_group_text_only',match_mode=args.match)
        result['matching_groups']=len(citations);result['records']=citations[args.offset:args.offset+args.limit]
        for row in result['records']:
            links=attached.get(row['example_id'],[]);row['book_marker_status']='current_sidecar_records_present'if links else'not_in_current_marker_sidecar'
            row['book_marker_records']=[dict(record=r,context=contexts[r['context_collection']][r['context_id']])for r in links]
            row['marker_scope_warning_zh']='原印局部标记及助手范围解释，不认证全局不合法；同一来源组多个标记不增加来源组数。'
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
