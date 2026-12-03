"""Offline lookup of frozen textbook judgment scopes; links are not labels."""
import argparse,collections,hashlib,json
from pathlib import Path

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(value.encode('utf8')).hexdigest()
def read(path):return json.loads(path.read_text('utf8'))
def boundary(position,edits):
    delta=0
    for edit in sorted(edits,key=lambda e:e['start']):
        a=edit['start'];b=a+len(edit['old'])
        if b<=position:delta+=len(edit['new'])-len(edit['old'])
        elif a<position<b:
            old,new=edit['old'],edit['new'];prefix=0;suffix=0
            while prefix<min(len(old),len(new))and old[prefix]==new[prefix]:prefix+=1
            while suffix<min(len(old),len(new))-prefix and old[-suffix-1]==new[-suffix-1]:suffix+=1
            if position<=a+prefix:return position+delta
            if position>=b-suffix:return a+delta+len(new)-(b-position)
            raise ValueError('Boundary cuts changed text')
        elif a>=position:break
    return position+delta

def combine_evidence(provenance):
    """Derive the aggregate from retained original audits, without new judgments."""
    fields=['residual_id','source_unit','unit_title','state','source_start','source_end','source_text','source_text_sha256','candidate_text','candidate_text_sha256','source_unit_sha256','candidate_unit_sha256','edits','page_evidence']
    paragraphs={};events=[]
    for name in ['initial_queue.json','supplement_contexts.json','restriction_contexts.json']:
        for p in provenance[name]['records']:
            row={k:p[k]for k in fields}
            if p['residual_id']in paragraphs and paragraphs[p['residual_id']]!=row:raise ValueError('Overlapping source paragraph differs')
            paragraphs[p['residual_id']]=row
    for name in ['initial_audit.json','supplement_audit.json','restriction_audit.json']:
        for source in provenance[name]['events']:
            e=dict(source)
            e['target_anchor_kind']='selected_target_text'if 'target_quote'in e else'cue_only_not_example_target'
            if 'target_quote'not in e:
                e.update(target_quote=e['cue']['cue'],target_source_start=e['cue']['source_start'],target_source_end=e['cue']['source_end'])
            events.append(e)
    for p in paragraphs.values():
        cues=[e['cue']for e in events if e['residual_id']==p['residual_id']]
        if len({(h['source_start'],h['source_end'])for h in cues})!=len(cues):raise ValueError('Overlapping cue position counted twice')
        p['cue_hits']=sorted(cues,key=lambda h:(h['source_start'],h['source_end']))
    return sorted(paragraphs.values(),key=lambda p:p['residual_id']),events

def make_links(events,paragraphs,groups):
    result=[]
    for e in events:
        p=paragraphs[e['residual_id']]
        for g in groups:
            if g['source_unit']!=e['source_unit']:continue
            a=max(g['source_start'],p['source_start']);b=min(g['source_end'],p['source_end'])
            if a>=b:continue
            target=max(g['source_start'],e['target_source_start'])<min(g['source_end'],e['target_source_end'])
            kind='same_paragraph_background'
            if target and e['relation_role']!='substring_false_positive':kind='cue_text_overlap_not_example_target'if e.get('target_anchor_kind')=='cue_only_not_example_target'else'target_anchor_text_overlap'
            result.append(dict(event_id=e['event_id'],example_id=g['example_id'],state=g['state'],link_kind=kind,paragraph_overlap_start=a,paragraph_overlap_end=b,semantic_judgment_inherited=False))
    return result

def load(root):
    root=Path(root).resolve();m=read(root/'manifest.json')
    actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    if actual!=set(m['files'])|{'manifest.json'}:raise ValueError('Judgment payload inventory differs')
    for name,h in m['files'].items():
        p=(root/name).resolve()
        if not p.is_relative_to(root)or sha(p)!=h:raise ValueError('Changed or outside judgment payload')
    if m['independent_expert_reviews']!=0 or m['natural_frequency_assessed']or m['global_acceptability_certified']:raise ValueError('Unsupported certification')
    parent=read(root/'parent_manifest.json')
    for name in ['source_units.json','source_unit_pins.json']:
        if sha(root/name)!=parent['files'][name]:raise ValueError('Parent source binding differs')
    units=read(root/'source_units.json');pins=read(root/'source_unit_pins.json')
    if len(units)!=100 or set(units)!=set(pins):raise ValueError('Frozen unit inventory differs')
    for code,u in units.items():
        p=pins[code]
        if digest(u['source_text'])!=p['source_unit_sha256']or digest(u['candidate_text'])!=p['candidate_unit_sha256']or u['state']!=p['state']:raise ValueError('Frozen source unit differs')
        cursor=0;parts=[]
        for e in sorted(u['edits'],key=lambda e:e['start']):
            a=e['start'];b=a+len(e['old'])
            if a<cursor or u['source_text'][a:b]!=e['old']:raise ValueError('Stale source edit')
            parts.extend([u['source_text'][cursor:a],e['new']]);cursor=b
        if ''.join(parts)+u['source_text'][cursor:]!=u['candidate_text']:raise ValueError('Candidate source replay differs')
    q=read(root/'queue.json');audit=read(root/'audit.json')
    if sha(root/'queue.json')!=audit['queue_sha256']or sha(root/'source_units.json')!=audit['source_units_sha256']:raise ValueError('Audit source edition differs')
    reading=read(root/'reading_contexts.json')
    if sha(root/'reading_contexts.json')!=audit['reading_contexts_sha256']or reading['complete_target_paragraphs']!=q['records']:raise ValueError('Reading context binding differs')
    for r in reading['additional_residual_neighbors']+reading['additional_unit_windows']:
        if units[r['source_unit']]['source_text'][r['source_start']:r['source_end']]!=r['source_text']or digest(r['source_text'])!=r['source_text_sha256']:raise ValueError('Supplemental context differs')
    paragraphs={p['residual_id']:p for p in q['records']};events=audit['events'];expected_paragraphs=25;expected_events=31
    if m.get('aggregate_original_audits'):
        names=['initial_queue.json','initial_audit.json','initial_contexts.json','supplement_audit.json','supplement_contexts.json','restriction_audit.json','restriction_contexts.json']
        provenance={name:read(root/'provenance'/name)for name in names}
        expected_rows,expected_rows_events=combine_evidence(provenance)
        if q['records']!=expected_rows or events!=expected_rows_events:raise ValueError('Aggregate differs from original audits')
        for audit_name,context_name,field in [('initial_audit.json','initial_contexts.json','reading_contexts_sha256'),('supplement_audit.json','supplement_contexts.json','context_snapshot_sha256'),('restriction_audit.json','restriction_contexts.json','context_snapshot_sha256')]:
            if provenance[audit_name][field]!=sha(root/'provenance'/context_name):raise ValueError('Original reading binding differs')
        if provenance['initial_audit.json']['queue_sha256']!=sha(root/'provenance/initial_queue.json'):raise ValueError('Original queue binding differs')
        expected_windows=sum([provenance[name]['additional_unit_windows']for name in ['initial_contexts.json','supplement_contexts.json','restriction_contexts.json']],[])
        if reading['additional_unit_windows']!=expected_windows or reading['additional_residual_neighbors']!=provenance['initial_contexts.json']['additional_residual_neighbors']:raise ValueError('Aggregate reading differs from original snapshots')
        for alias in ['initial_audit.json','supplement_audit.json','restriction_audit.json']:
            if provenance[alias]['source_units_sha256']!=sha(root/'source_units.json'):raise ValueError('Original audit source edition differs')
        expected_paragraphs=70;expected_events=86
    if len(paragraphs)!=expected_paragraphs or len(q['records'])!=expected_paragraphs or len(events)!=expected_events or len({e['event_id']for e in events})!=expected_events:raise ValueError('Judgment scope inventory differs')
    for p in paragraphs.values():
        u=units[p['source_unit']];a=p['source_start'];b=p['source_end']
        if not 0<=a<b<=len(u['source_text'])or u['source_text'][a:b]!=p['source_text']or digest(p['source_text'])!=p['source_text_sha256']:raise ValueError('Paragraph source span differs')
        if u['candidate_text'][boundary(a,u['edits']):boundary(b,u['edits'])]!=p['candidate_text']or digest(p['candidate_text'])!=p['candidate_text_sha256']:raise ValueError('Paragraph candidate differs')
        if p['state']!=u['state']:raise ValueError('Paragraph source state differs')
    matched=[]
    for e in events:
        p=paragraphs[e['residual_id']];u=units[e['source_unit']];h=e['cue'];a=h['source_start'];b=h['source_end'];ta=e['target_source_start'];tb=e['target_source_end']
        if e['source_unit']!=p['source_unit']or e['state']!=p['state']:raise ValueError('Event source state differs')
        if not p['source_start']<=a<b<=p['source_end']or u['source_text'][a:b]!=h['cue']or h not in p['cue_hits']:raise ValueError('Event cue differs')
        if not p['source_start']<=ta<tb<=p['source_end']or u['source_text'][ta:tb]!=e['target_quote']:raise ValueError('Event target differs')
        if any(e[k]for k in ['independent_expert_review','global_acceptability_certified','negative_example_assigned','source_isolation_lifted']):raise ValueError('Unrecorded judgment promotion')
        matched.append((e['residual_id'],a,b))
    expected=[(p['residual_id'],h['source_start'],h['source_end'])for p in paragraphs.values()for h in p['cue_hits']]
    if sorted(matched)!=sorted(expected):raise ValueError('Cue coverage differs')
    groups=[json.loads(s)for s in(root/'group_spans.jsonl').read_text('utf8').splitlines()]
    if len(groups)!=2178 or len({g['example_id']for g in groups})!=2178:raise ValueError('Original source group inventory differs')
    for g in groups:
        u=units[g['source_unit']];a=g['source_start'];b=g['source_end']
        if not 0<=a<b<=len(u['source_text'])or digest(u['source_text'][a:b])!=g['source_text_sha256']:raise ValueError('Corpus source span differs')
        if digest(u['candidate_text'][boundary(a,u['edits']):boundary(b,u['edits'])])!=g['candidate_text_sha256']or g['state']!=u['state']:raise ValueError('Corpus candidate or state differs')
    if sum(g['state']=='original_source_ready'for g in groups)!=511 or sum(g['state']!='withheld'for g in groups)!=2061:raise ValueError('Original corpus eligibility differs')
    links=read(root/'links.json')
    if links!=make_links(events,paragraphs,groups):raise ValueError('Judgment/corpus links differ')
    return events,paragraphs,groups,links,units

def visible(rows,include_candidates=False):
    return [r for r in rows if r['state']=='original_source_ready'or(include_candidates and r['state']!='withheld')]

def main():
    p=argparse.ArgumentParser(description='显式教材判断及来源组偏移回查；关系不自动赋正负标签。')
    p.add_argument('command',choices=['stats','lookup','show']);p.add_argument('--collection',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--include-candidates',action='store_true');p.add_argument('--query');p.add_argument('--id');p.add_argument('--example-id');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=10);args=p.parse_args()
    if args.offset<0 or not 1<=args.limit<=100:p.error('offset must be nonnegative; limit must be 1–100')
    events,paragraphs,groups,links,units=load(args.collection);selected=visible(events,args.include_candidates);gs={g['example_id']:g for g in visible(groups,args.include_candidates)};ls=[l for l in links if l['example_id']in gs]
    if args.id:selected=[e for e in selected if e['event_id']==args.id]
    if args.example_id:selected=[e for e in selected if any(l['example_id']==args.example_id and l['event_id']==e['event_id']for l in ls)]
    if args.query:
        terms=args.query.casefold().split();selected=[e for e in selected if all(t in json.dumps(dict(event=e,paragraph=paragraphs[e['residual_id']]['source_text']),ensure_ascii=False).casefold()for t in terms)]
    if args.command=='lookup'and not args.query and not args.example_id:p.error('lookup requires --query or --example-id')
    if args.command=='show'and not args.id:p.error('show requires --id')
    ids={e['event_id']for e in selected};active=[l for l in ls if l['event_id']in ids]
    result=dict(frozen_events=len(events),visible_events=len(selected),visible_roles=dict(collections.Counter(e['relation_role']for e in selected)),linked_source_groups=len({l['example_id']for l in active}),link_records=len(active),link_kinds=dict(collections.Counter(l['link_kind']for l in active)),independent_expert_reviews=0,natural_frequency_assessed=False,warning_zh='判断权威为本书局部立场，范围说明为助手阅读。目标锚文字重叠、仅判断词锚或同段背景均不自动继承判断，不是正负金标；无记录不等于正例。')
    if args.command!='stats':
        result['records']=[]
        for e in selected[args.offset:args.offset+args.limit]:
            attached=[]
            for l in active:
                if l['event_id']!=e['event_id']:continue
                g=gs[l['example_id']];u=units[g['source_unit']];a=g['source_start'];b=g['source_end']
                attached.append(dict(link=l,source_group=dict(g,source_text=u['source_text'][a:b],candidate_text=u['candidate_text'][boundary(a,u['edits']):boundary(b,u['edits'])])))
            result['records'].append(dict(event=e,paragraph=paragraphs[e['residual_id']],linked_groups=attached))
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
