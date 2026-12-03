"""Read exact unstarred fragments with their frozen judgment support."""
import argparse,collections,json
from pathlib import Path
from aspect_judgment_scope_lookup import load as load_parent,read,sha,digest,boundary,visible

def group_links(row,groups):
    links=[];a=row['source_start'];b=row['source_end']
    for g in groups:
        if g['source_unit']!=row['source_unit']:continue
        left=max(a,g['source_start']);right=min(b,g['source_end'])
        if left<right:links.append(dict(example_id=g['example_id'],state=g['state'],relation='whole_fragment_contained_in_existing_group'if g['source_start']<=a<b<=g['source_end']else'partial_text_overlap_only',overlap_start=left,overlap_end=right,judgment_inherited_by_entire_group=False))
    return links

def load(parent,path):
    events,paragraphs,groups,_,units=load_parent(parent);data=read(path);rows=data['records'];byevent={e['event_id']:e for e in events}
    if data['parent_judgment_manifest_sha256']!=sha(parent/'manifest.json')or data['parent_audit_sha256']!=sha(parent/'audit.json')or data['source_units_sha256']!=sha(parent/'source_units.json'):raise ValueError('Fragment parent edition differs')
    if len(rows)!=14 or len({r['fragment_id']for r in rows})!=14:raise ValueError('Fragment inventory differs')
    if set(data['paragraph_contexts'])!={r['residual_id']for r in rows}:raise ValueError('Fragment paragraph inventory differs')
    for key,p in data['paragraph_contexts'].items():
        if p!=paragraphs[key]:raise ValueError('Fragment full context differs')
    for r in rows:
        u=units[r['source_unit']];p=paragraphs[r['residual_id']];a=r['source_start'];b=r['source_end']
        if r['source_unit']!=p['source_unit']or r['state']!=p['state']:raise ValueError('Fragment source state differs')
        if not p['source_start']<=a<b<=p['source_end']or u['source_text'][a:b]!=r['source_text']or digest(r['source_text'])!=r['source_text_sha256']or'*'in r['source_text']:raise ValueError('Fragment source span differs')
        ca=boundary(a,u['edits']);cb=boundary(b,u['edits'])
        if (ca,cb)!=(r['candidate_start'],r['candidate_end'])or u['candidate_text'][ca:cb]!=r['candidate_text']:raise ValueError('Fragment candidate projection differs')
        e=byevent[r['supporting_event_id']]
        if e['residual_id']!=r['residual_id']or e['cue']!=r['supporting_cue']:raise ValueError('Fragment supporting cue differs')
        if any(r[k]for k in ['fragment_contains_ascii_star','independent_expert_review','global_ungrammaticality_certified','natural_frequency_evidence','source_isolation_lifted']):raise ValueError('Unrecorded fragment certification')
        if r['existing_group_links']!=group_links(r,groups):raise ValueError('Fragment source group links differ')
    return rows,data['paragraph_contexts'],byevent

def main():
    p=argparse.ArgumentParser(description='局部判断只附精确句段，不传播到整组。');p.add_argument('command',choices=['stats','lookup','show']);p.add_argument('--parent',type=Path,required=True);p.add_argument('--fragments',type=Path,required=True);p.add_argument('--include-candidates',action='store_true');p.add_argument('--id');p.add_argument('--query');p.add_argument('--example-id');args=p.parse_args()
    rows,contexts,events=load(args.parent,args.fragments);selected=visible(rows,args.include_candidates)
    if args.id:selected=[r for r in selected if r['fragment_id']==args.id]
    if args.example_id:selected=[r for r in selected if any(l['example_id']==args.example_id for l in r['existing_group_links'])]
    if args.query:
        terms=args.query.casefold().split();selected=[r for r in selected if all(t in json.dumps(r,ensure_ascii=False).casefold()for t in terms)]
    if args.command=='show'and not args.id:p.error('show requires --id')
    if args.command=='lookup'and not args.query and not args.example_id:p.error('lookup requires --query or --example-id')
    result=dict(frozen_fragments=len(rows),visible_fragments=len(selected),roles=dict(collections.Counter(r['role']for r in selected)),linked_original_groups=len({l['example_id']for r in selected for l in r['existing_group_links']}),fragments_outside_selected_groups=sum(not r['existing_group_links']for r in selected),new_source_groups=0,independent_expert_reviews=0,natural_frequency_assessed=False,warning_zh='本书局部判断及助手范围解读；否定释读不等于句子本身不合法，通常不用不等于全语境禁令，无记录不等于正例。')
    if args.command!='stats':result['records']=[dict(fragment=r,context=contexts[r['residual_id']],supporting_event=events[r['supporting_event_id']])for r in selected]
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
