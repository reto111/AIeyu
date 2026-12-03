"""Check a copied semantic-review CSV; never fill ratings or certify reviewers."""
import argparse
import collections
import csv
import json
from pathlib import Path
from aspect_claim_review_packet_verify import verify, sha

DEFAULT = Path(__file__).resolve().parents[1]/'data/processed/aspect_reference/research_exports/aspect_claim_semantic_review_20261027_001'


def validate(packet, annotations):
    packet=Path(packet).resolve();annotations=Path(annotations).resolve();verify(packet)
    protocol=json.loads((packet/'protocol.json').read_text('utf8'));fields=protocol['rating_fields'];keys=['code','claim_number','reviewer_slot'];claims=[json.loads(line)for line in(packet/'claims.jsonl').read_text('utf8').splitlines()];states={(c['code'],c['claim_number']):c['state']for c in claims};expected={(code,number,slot)for code,number in states for slot in protocol['reviewer_slots']}
    with annotations.open(encoding='utf-8-sig',newline='')as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=keys+fields:raise ValueError('Review copy columns differ from frozen template')
        rows=list(reader)
    seen=set();complete=set();partial=filled=0;complete_states=collections.Counter()
    for line,row in enumerate(rows,2):
        if None in row or any(v is None for v in row.values()):raise ValueError(f'Malformed CSV row {line}')
        try:identity=(row['code'],int(row['claim_number']),row['reviewer_slot'])
        except ValueError as exc:raise ValueError(f'Invalid claim number at row {line}')from exc
        if identity not in expected or identity in seen:raise ValueError(f'Unknown or duplicate review key at row {line}')
        seen.add(identity);values={key:row[key].strip()for key in fields}
        for key in fields:
            if key!='evidence_note'and values[key]and values[key]not in protocol['rubric'][key]:raise ValueError(f'Unknown {key} value at row {line}: {values[key]}')
        count=sum(bool(value)for value in values.values());filled+=count
        if count==6:complete.add(identity);complete_states[states[identity[:2]]]+=1
        elif count:partial+=1
    if seen!=expected:raise ValueError('Review copy must retain all 700 stable keys, including untouched rows')
    both=sum(all((code,number,slot)in complete for slot in ['A','B'])for code,number in states)
    return dict(packet_manifest_sha256=sha(packet/'manifest.json'),annotations_sha256=sha(annotations),rows=len(rows),claims=len(states),rating_cells=4200,filled_cells=filled,fully_filled_rows=len(complete),partly_filled_rows=partial,untouched_rows=len(rows)-len(complete)-partial,claims_with_both_slots_fully_filled=both,fully_filled_rows_by_source_state=dict(complete_states),reviewer_identity_and_independence_status='not_determined_by_file_validator',source_state_upgrades=0,accuracy_computed=False,agreement_computed=False,ratings_modified=False,warning_zh='只检查填写副本的字段、允许值和稳定键；完整一行不等于一次真实独立专家评阅。身份、资格、日期、独立填写及分歧裁决另记；未定/部分支持保留，隔离来源不因填表释放。')


def main():
    parser=argparse.ArgumentParser(description='校验350卡双槽评阅副本，不改原表、不认定专家身份、不自动算准确率。')
    parser.add_argument('--packet',type=Path,default=DEFAULT);parser.add_argument('--annotations',type=Path,required=True);args=parser.parse_args()
    try:value=validate(args.packet,args.annotations)
    except(ValueError,KeyError,TypeError,OSError)as exc:parser.exit(2,f'Semantic review copy validation failed: {exc}\n')
    print(json.dumps(value,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
