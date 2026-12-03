"""Read the frozen book-marker sidecar without changing the corpus query policy."""
import argparse,collections,hashlib,json
from pathlib import Path

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(text):return hashlib.sha256(text.encode('utf8')).hexdigest()
def read(path):return json.loads(path.read_text('utf8'))
def local(root,name):
    path=(root/name).resolve()
    if not path.is_relative_to(root.resolve()):raise ValueError('Outside marker sidecar')
    return path
def boundary(position,edits):
    delta=0
    for edit in sorted(edits,key=lambda e:e['start']):
        start=edit['start'];old=edit['old'];new=edit['new'];end=start+len(old)
        if end<=position:delta+=len(new)-len(old)
        elif start<position<end:
            prefix=0
            while prefix<min(len(old),len(new))and old[prefix]==new[prefix]:prefix+=1
            suffix=0
            while suffix<min(len(old),len(new))-prefix and old[-suffix-1]==new[-suffix-1]:suffix+=1
            if position<=start+prefix:return position+delta
            if position>=end-suffix:return start+delta+len(new)-(end-position)
            raise ValueError('Marker range cuts changed text')
        elif start>=position:break
    return position+delta

def make_records(stars,questions):
    rows=[]
    for row in stars['records']:
        rows.append(dict(record_id=f"AS-BOOK-STAR-{row['case']:03}",kind='asterisk_group',source_code=row['source_unit'],state=row['state'],example_ids=[row['example_id']],source_start=row['source_start'],source_end=row['source_end'],source_text=row['source_text'],candidate_text=row['candidate_text'],marker_offsets=[m['source_unit_offset']for m in row['markers']],context_id=row['context_id'],context_collection='star',role=row['restriction_kind'],marker_scope=row['marker_scope'],book_analysis_zh=row['book_analysis_zh'],scope_qualification_zh=row['scope_qualification_zh'],analysis_status=row['analysis_status'],natural_frequency_evidence=False,independent_acceptability_assessed=False))
    for row in questions['context_reviewed_prefix_markers']:
        rows.append(dict(record_id=row['marker_id'],kind='question_marker',source_code=row['source_code'],state=row['state'],example_ids=row['selected_example_ids'],source_start=row['source_unit_offset'],source_end=row['source_unit_offset']+1,source_text=row['marker'],candidate_text=row['marker'],marker_offsets=[row['source_unit_offset']],context_id=row['context_id'],context_collection='question',role=row['role'],marker_scope='local_prefix_marker',book_analysis_zh=row['book_analysis_zh'],scope_qualification_zh=row['scope_qualification_zh'],analysis_status='assistant_reading_of_book_marker_not_independent_acceptability',natural_frequency_evidence=False,independent_acceptability_assessed=False))
    return rows

def load(root):
    root=Path(root).resolve();m=read(root/'manifest.json')
    actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    if actual!=set(m['files'])|{'manifest.json'}:raise ValueError('Marker file inventory differs')
    for name,h in m['files'].items():
        if sha(local(root,name))!=h:raise ValueError('Changed marker payload')
    parent=read(root/'parent_manifest.json')
    if sha(root/'parent_manifest.json')!=m['parent_manifest_sha256']:raise ValueError('Parent manifest differs')
    if sha(root/'source_unit_pins.json')!=parent['files']['source_unit_pins.json']:raise ValueError('Frozen source pins differ')
    pins=read(root/'source_unit_pins.json');units=read(root/'source_units.json')
    for code,u in units.items():
        pin=pins[code]
        if digest(u['source_text'])!=pin['source_unit_sha256']or digest(u['candidate_text'])!=pin['candidate_unit_sha256']or u['state']!=pin['state']:raise ValueError('Source unit binding differs')
        parts=[];cursor=0
        for edit in sorted(u['edits'],key=lambda e:e['start']):
            a=edit['start'];b=a+len(edit['old'])
            if a<cursor or u['source_text'][a:b]!=edit['old']:raise ValueError('Stale marker source edit')
            parts.extend([u['source_text'][cursor:a],edit['new']]);cursor=b
        if ''.join(parts)+u['source_text'][cursor:]!=u['candidate_text']:raise ValueError('Marker candidate replay differs')
    stars=read(root/'star_scope_audit_20261027_001.json');questions=read(root/'question_marker_audit_20261027_001.json')
    for name,pin in [('star',stars),('question',questions)]:
        if sha(root/pin['context_snapshot'])!=pin['context_snapshot_sha256']:raise ValueError('Context snapshot binding differs')
    if stars['parent_collection_manifest_sha256']!=m['parent_manifest_sha256']:raise ValueError('Star report source edition differs')
    parent_refs=[h for p,h in questions['source_pins'].items()if p.endswith('/aspect_claim_context_support_20261027_004/manifest.json')]
    if parent_refs!=[m['parent_manifest_sha256']]:raise ValueError('Question report source edition differs')
    contexts={name:{r['context_id']:r for r in read(root/report['context_snapshot'])}for name,report in [('star',stars),('question',questions)]}
    for group in contexts.values():
        for row in group.values():
            u=units[row['source_code']];a=row['source_start'];b=row['source_end']
            if not 0<=a<b<=len(u['source_text'])or u['source_text'][a:b]!=row['source_text']or digest(row['source_text'])!=row['source_text_sha256']:raise ValueError('Marker context source span differs')
            left=boundary(a,u['edits']);right=boundary(b,u['edits'])
            if u['candidate_text'][left:right]!=row['candidate_text']or digest(row['candidate_text'])!=row['candidate_text_sha256']:raise ValueError('Marker context candidate span differs')
    rows=[json.loads(s)for s in(root/'records.jsonl').read_text('utf8').splitlines()]
    if rows!=make_records(stars,questions):raise ValueError('Marker record differs from frozen audit')
    if len(rows)!=58 or len({r['record_id']for r in rows})!=58:raise ValueError('Marker scope differs')
    for row in rows:
        u=units[row['source_code']];a=row['source_start'];b=row['source_end'];expected='*'if row['kind']=='asterisk_group'else'?'
        if row['state']!=u['state']or u['source_text'][a:b]!=row['source_text']:raise ValueError('Marker record source or state differs')
        if u['candidate_text'][boundary(a,u['edits']):boundary(b,u['edits'])]!=row['candidate_text']:raise ValueError('Marker record candidate differs')
        context=contexts[row['context_collection']][row['context_id']]
        if context['source_code']!=row['source_code']or not context['source_start']<=a<b<=context['source_end']:raise ValueError('Marker context association differs')
        for i in row['marker_offsets']:
            if u['source_text'][i]!=expected or u['candidate_text'][boundary(i,u['edits'])]!=expected:raise ValueError('Marker character position differs')
        if not row['scope_qualification_zh']or row['natural_frequency_evidence']or row['independent_acceptability_assessed']:raise ValueError('Unsupported marker certification')
    return rows,contexts,dict(total_records=58,asterisk_groups=40,asterisk_positions=50,prefix_question_markers=18,all_marker_positions=68,full_source_units=len(units),context_windows=25,independent_acceptability_reviews=0)

def select(rows,include_candidates=False,kind=None,query=None,record_id=None,example_id=None):
    result=[]
    terms=(query or'').casefold().split()
    for row in rows:
        if row['state']=='withheld'or(row['state']!='original_source_ready'and not include_candidates):continue
        if kind and row['kind']!=kind:continue
        if record_id and row['record_id']!=record_id:continue
        if example_id and example_id not in row['example_ids']:continue
        haystack=' '.join([row['source_code'],row['source_text'],row['candidate_text'],row['role'],row['book_analysis_zh'],row['scope_qualification_zh'],*row['example_ids']]).casefold()
        if terms and not all(term in haystack for term in terms):continue
        result.append(row)
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--collection',type=Path,required=True);p.add_argument('command',choices=['stats','lookup','show']);p.add_argument('--include-candidates',action='store_true');p.add_argument('--kind',choices=['asterisk_group','question_marker']);p.add_argument('--query');p.add_argument('--id');p.add_argument('--example-id');args=p.parse_args()
    rows,contexts,totals=load(args.collection);visible=select(rows,args.include_candidates,args.kind,args.query,args.id,args.example_id)
    if args.command=='stats':result=dict(frozen_scope=totals,visible_records=len(visible),visible_marker_positions=sum(len(r['marker_offsets'])for r in visible),source_states=dict(collections.Counter(r['state']for r in visible)),roles=dict(collections.Counter(r['role']for r in visible)),independent_acceptability_assessed=False,natural_frequency_assessed=False)
    else:result=[dict(record=row,context=contexts[row['context_collection']][row['context_id']],interpretation_zh='仅回查教材标记及助手范围说明，不认证普遍不合法、独立母语判断或自然语料频率。')for row in visible]
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
