"""Summarize frozen typed model reviews without altering model or human records."""
import argparse
import collections
import csv
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path
from run_aspect_remaining_review import schema_errors

def read(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')

def field_matches(source,path,quote):
    """Check literal field values or JSON fragments, preserving original characters."""
    # Use an explicit parser to reject fabricated field paths.
    parts=re.findall(r'[A-Za-z_][A-Za-z_0-9]*|\d+',path)
    if not parts:return []
    # The transmitted documents wrap each complete source as {document_id, source}.
    # Accept that explicit wrapper, while retaining the raw field path in reports.
    if parts[0]=='source' and 'source' not in source:parts=parts[1:]
    if not parts:return []
    node=source;parent=None;key=None
    try:
        for part in parts:
            parent=node;key=int(part) if isinstance(node,list) else part;node=node[key]
    except (KeyError,IndexError,TypeError):return []
    matches=[]
    if isinstance(node,str) and quote in node:matches.append('literal_field_value')
    if quote and quote in json.dumps(node,ensure_ascii=False):matches.append('serialized_field_value')
    if isinstance(parent,dict) and quote and quote in json.dumps({key:node},ensure_ascii=False):matches.append('serialized_named_field')
    if quote==str(key):matches.append('field_name_only')
    return sorted(set(matches))

def summarize(folder,out):
    folder=Path(folder);out=Path(out);assert not out.exists()
    tasks=read(folder/'tasks.json');protocol=read(folder/'protocol.json');schemas=read(folder/'review_schemas.json')
    for rel,pin in read(folder/'manifest.json')['files'].items():assert sha(folder/rel)==pin,rel
    bytask={t['task_id']:t for t in tasks};results={};checks=[];flags=[]
    attempts=list((folder/'attempts').glob('*.json'));spent=Decimal(0)
    for marker in attempts:
        item=read(marker);response=folder/'responses'/marker.name
        if not response.exists():
            spent+=Decimal(item['reserve_cny']);results[(item['task_id'],item['provider'])]={'status':'interrupted_unknown','record':None}
            continue
        d=read(response);spent+=Decimal(d.get('charged_upper_bound_cny',item['reserve_cny']))
        task=bytask[item['task_id']];parsed=d.get('parsed');valid=isinstance(parsed,dict)
        errors=schema_errors(parsed,schemas[task['kind']]) if valid else ['missing JSON object']
        if valid and parsed.get('task_id')!=task['task_id']:errors.append('task_id mismatch')
        status='valid' if not d.get('error') and d.get('finish_reason')=='stop' and not errors else 'invalid_or_failed'
        results[(task['task_id'],item['provider'])]=dict(status=status,record=d,schema_errors=errors,response_file=response.as_posix())
        if status!='valid':continue
        sources=task['reference_pool']+task['actual_sources']
        for index,e in enumerate(parsed['evidence']):
            candidates=[s for s in sources if s['code']==e['code']]
            matched=[]
            for s in candidates:
                match=field_matches(s,e['source_field'],e['quote'])
                if match:matched.append(dict(code=s['code'],source_id=s.get('reference_id',s.get('actual_source_id')),match_types=match))
            aliases={s.get('reference_id',s.get('actual_source_id')) for s in candidates}
            valid_ids=bool(e['source_ids']) and set(e['source_ids'])<=aliases
            okay=bool(matched) and valid_ids and bool(e['quote'])
            checks.append(dict(task_id=task['task_id'],provider=item['provider'],evidence_index=index,
                code=e['code'],source_field=e['source_field'],quote=e['quote'],source_ids=e['source_ids'],
                literal_match_found=bool(matched),source_ids_match_code=valid_ids,matches=matched,requires_followup=not okay))
            if not okay:flags.append(dict(task_id=task['task_id'],provider=item['provider'],type='reviewer_evidence_location',detail=f'evidence[{index}]'))
        candidate=task['candidate']
        originals=[q for c in candidate.get('claims',[]) for q in c.get('citations',[])] if task['kind']=='answer' else candidate.get('parent_citations',[])
        if not originals and parsed['original_citation']!='不适用':
            flags.append(dict(task_id=task['task_id'],provider=item['provider'],type='no_original_quotes_but_citation_scored',detail=parsed['original_citation']))
        covered=collections.Counter((q['source_id'],q['original_quote']) for q in parsed['citation_checks'])
        expected=collections.Counter((q['source_id'],q['quote']) for q in originals)
        # Duplicate parent quotes may recur in full answers; one check may cover identical repeats.
        if set(covered)!=set(expected):
            flags.append(dict(task_id=task['task_id'],provider=item['provider'],type='original_citation_check_coverage',detail=dict(missing=[list(q) for q in set(expected)-set(covered)],extra=[list(q) for q in set(covered)-set(expected)])))
    assert len(attempts)<=370 and spent<=150
    comparisons=[];agreement=collections.defaultdict(lambda:dict(pairs=0,identical_labels=0))
    for t in tasks:
        q=results.get((t['task_id'],'QWEN'),{'status':'not_attempted'});k=results.get((t['task_id'],'KIMI'),{'status':'not_attempted'})
        pair=q['status']=='valid' and k['status']=='valid'
        fields=['boundary','content','original_citation']+({'claim':['scope_support','source_attribution'],'answer':['task_response','refusal','source_attribution'],'inference':['premise_support','conclusion_support','inference_support']}[t['kind']])
        differences=[f for f in fields if q['record']['parsed'][f]!=k['record']['parsed'][f]] if pair else []
        if pair:
            for field in fields:
                item=agreement[(t['kind'],field)];item['pairs']+=1
                item['identical_labels']+=q['record']['parsed'][field]==k['record']['parsed'][field]
        task_flags=[f for f in flags if f['task_id']==t['task_id']]
        priority=not pair or bool(differences) or bool(task_flags)
        comparisons.append(dict(task_id=t['task_id'],kind=t['kind'],batch_id=t['batch_id'],question_id=t['question_id'],
            qwen_status=q['status'],kimi_status=k['status'],complete_valid_pair=pair,different_fields=differences,
            location_or_protocol_flags=len(task_flags),priority='优先据源核对' if priority else '一致项仍需抽查',user_accepted=False))
    summary=dict(tasks=len(tasks),attempts=len(attempts),received_response_records=sum((folder/'responses'/p.name).exists() for p in attempts),
        valid_model_opinions=sum(r['status']=='valid' for r in results.values()),
        unknown_interrupted_outcomes=sum(r['status']=='interrupted_unknown' for r in results.values()),
        complete_valid_pairs=sum(r['complete_valid_pair'] for r in comparisons),
        different_label_pairs=sum(bool(r['different_fields']) for r in comparisons),
        reviewer_evidence_quotes=len(checks),evidence_location_followups=sum(r['requires_followup'] for r in checks),
        all_protocol_flags=len(flags),priority_tasks=sum(r['priority']=='优先据源核对' for r in comparisons),
        consensus_sample_tasks=sum(r['priority']=='一致项仍需抽查' for r in comparisons),
        conservative_cost_upper_bound_cny=str(spent),maximum_calls=370,maximum_cost_cny='150',automatic_retries=0,
        previous_user_accepted_tasks=20,new_user_acceptances=0,new_independent_expert_reviews=0,
        interpretation='Machine comparison and literal evidence location only; no correctness-rate estimate or automatic semantic certification.')
    out.mkdir(parents=True)
    write(out/'summary.json',summary);write(out/'evidence_location_checks.json',checks);write(out/'protocol_followups.json',flags);write(out/'comparison.json',comparisons)
    with (out/'field_agreement.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['kind','field','valid_pairs','identical_labels','different_labels']);writer.writeheader()
        for (kind,field),counts in sorted(agreement.items()):
            writer.writerow(dict(kind=kind,field=field,valid_pairs=counts['pairs'],identical_labels=counts['identical_labels'],different_labels=counts['pairs']-counts['identical_labels']))
    with (out/'review_queue.csv').open('w',encoding='utf-8-sig',newline='') as f:
        names=['task_id','kind','batch_id','question_id','qwen_status','kimi_status','different_fields','location_or_protocol_flags','priority','user_decision']
        writer=csv.DictWriter(f,fieldnames=names);writer.writeheader()
        for r in comparisons:writer.writerow({key:(';'.join(r[key]) if key=='different_fields' else r.get(key,'')) for key in names})
    lines=['# 剩余185项双模型原意见及复核队列','','```json',json.dumps(summary,ensure_ascii=False,indent=2),'```','',
           '以下原意见完整保留，未改为用户确认。字串定位不代表语义支持；标签一致仍须抽查。','']
    for t in tasks:
        c=next(r for r in comparisons if r['task_id']==t['task_id'])
        lines.extend([f"## {t['task_id']} ({t['kind']}, {t['batch_id']})",'',t['question'],'','原候选：','','```json',json.dumps(t['candidate'],ensure_ascii=False,indent=2),'```','',
            '优先级：'+c['priority']+'；分歧：'+','.join(c['different_fields'])+'。',''])
        for provider in ['QWEN','KIMI']:
            r=results.get((t['task_id'],provider),{'status':'not_attempted'})
            lines.extend([provider+'：'+r['status'],'','```json',json.dumps(r.get('record',{}).get('parsed',r.get('record',{})),ensure_ascii=False,indent=2),'```',''])
    (out/'MODEL_REVIEWS.md').write_text('\n'.join(lines),'utf8')
    print(json.dumps(summary,ensure_ascii=False));return summary
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();summarize(a.folder,a.output)
