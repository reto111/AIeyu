"""Validate an empty, source-informed expert review packet; never assign ratings."""
import argparse,collections,csv,hashlib,json
from pathlib import Path

def digest(text):return hashlib.sha256(text.encode('utf8')).hexdigest()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text('utf8'))
def lines(path):return [json.loads(s)for s in path.read_text('utf8').splitlines()]
def key(row):return row['code'],row['claim_number']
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
            raise ValueError('Evidence cuts changed text')
        elif start>=position:break
    return position+delta

def verify(root):
    manifest=read(root/'manifest.json');protocol=read(root/'protocol.json')
    actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    if actual!=set(manifest['files'])|{'manifest.json'}:raise ValueError('Review file inventory differs')
    for name,h in manifest['files'].items():
        path=(root/name).resolve()
        if not path.is_relative_to(root.resolve())or sha(path)!=h:raise ValueError('Changed or outside review file')
    if manifest['independent_review_completed']or manifest['model_verdicts_included']:raise ValueError('Unrecorded review or verdict disclosure')
    parent=read(root/'parent_manifest.json')
    if sha(root/'parent_manifest.json')!=manifest['parent_manifest_sha256']:raise ValueError('Parent manifest changed')
    for name in ['claims.jsonl','source_units.json','source_unit_pins.json']:
        if sha(root/name)!=parent['files'][name]:raise ValueError('Frozen parent payload differs')
    claims=lines(root/'claims.jsonl');indexed={key(r):r for r in claims};units=read(root/'source_units.json');pins=read(root/'source_unit_pins.json')
    if len(indexed)!=350 or len(claims)!=350 or len(units)!=100:raise ValueError('Unexpected frozen review scope')
    for code,u in units.items():
        pin=pins[code]
        if digest(u['source_text'])!=pin['source_unit_sha256']or digest(u['candidate_text'])!=pin['candidate_unit_sha256']or u['state']!=pin['state']:raise ValueError('Unit binding differs')
        parts=[];cursor=0
        for edit in sorted(u['edits'],key=lambda e:e['start']):
            a=edit['start'];b=a+len(edit['old'])
            if a<cursor or u['source_text'][a:b]!=edit['old']:raise ValueError('Stale candidate edit')
            parts.extend([u['source_text'][cursor:a],edit['new']]);cursor=b
        if ''.join(parts)+u['source_text'][cursor:]!=u['candidate_text']:raise ValueError('Candidate replay differs')
    for row in claims:
        u=units[row['code']]
        if row['state']!=u['state']or u['source_text'][row['source_start']:row['source_end']]!=row['quote']or digest(row['quote'])!=row['quote_sha256']:raise ValueError('Original claim quote differs')
    evidence=lines(root/'evidence.jsonl');byid={r['evidence_id']:r for r in evidence}
    if len(byid)!=len(evidence)or len(evidence)!=1055:raise ValueError('Evidence count differs')
    forbidden={'assistant_context_judgment','single_quote_model_assessment','reason_zh','qualification_zh','supports_zh','proposed_author_wording_zh'}
    for row in evidence:
        if forbidden.intersection(row):raise ValueError('Model verdict leaked into evidence')
        u=units[row['source_code']];a=row['source_start'];b=row['source_end']
        if not 0<=a<b<=len(u['source_text'])or u['source_text'][a:b]!=row['source_text']or digest(row['source_text'])!=row['source_text_sha256']:raise ValueError('Source evidence span differs')
        left=boundary(a,u['edits']);right=boundary(b,u['edits'])
        if u['candidate_text'][left:right]!=row['candidate_text']or digest(row['candidate_text'])!=row['candidate_text_sha256']:raise ValueError('Candidate evidence span differs')
        if parent['reviews'][row['source_review']]['sha256']!=row['source_review_sha256']:raise ValueError('Evidence review provenance differs')
    items=lines(root/'items.jsonl');itemkeys=[key(r)for r in items]
    if len(itemkeys)!=350 or set(itemkeys)!=set(indexed):raise ValueError('Review item keys differ')
    linked=[];events=[]
    for row in items:
        if row['state']!=indexed[key(row)]['state']or row['claim_text_sha256']!=digest(indexed[key(row)]['text_zh']):raise ValueError('Item claim binding differs')
        for event in row['evidence_events']:
            identity=(*key(row),event['source_review'],event['source_record_index']);events.append(identity)
            for eid in event['evidence_ids']:
                record=byid[eid]
                if key(record)!=key(row)or record['source_review']!=event['source_review']or record['source_record_index']!=event['source_record_index']:raise ValueError('Event evidence binding differs')
                linked.append(eid)
    if len(events)!=352 or len(set(events))!=352 or collections.Counter(linked)!=collections.Counter(byid.keys()):raise ValueError('Event or evidence links differ')
    fields=protocol['rating_fields'];slots=protocol['reviewer_slots']
    if len(fields)!=6 or slots!=['A','B']:raise ValueError('Review protocol scope differs')
    with(root/'annotations.csv').open(encoding='utf-8-sig',newline='')as file:
        reader=csv.DictReader(file)
        if reader.fieldnames!=['code','claim_number','reviewer_slot',*fields]:raise ValueError('Annotation columns differ')
        annotations=list(reader)
    expected={(c,n,s)for c,n in indexed for s in slots};seen=set()
    for row in annotations:
        identity=(row['code'],int(row['claim_number']),row['reviewer_slot'])
        if identity not in expected or identity in seen:raise ValueError('Annotation key differs')
        if any(row[f]!=''for f in fields):raise ValueError('Blank review packet contains a rating')
        seen.add(identity)
    if seen!=expected:raise ValueError('Annotation rows missing')
    return dict(verified=True,claims=350,source_units=100,source_states=dict(collections.Counter(r['state']for r in claims)),evidence_events=352,evidence_ranges=1055,reviewer_slots=2,annotation_rows=700,blank_rating_cells=4200,filled_cells=0,independent_review_completed=False,model_verdicts_included=False,source_informed_not_blinded_experiment=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);args=parser.parse_args();print(json.dumps(verify(args.root),ensure_ascii=False))
