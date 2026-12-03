"""Validate neutral inference-edge review copies; never certify reviewers or judgments."""
import argparse,datetime,hashlib,json,csv
from pathlib import Path

RATINGS=['关系边界处理','教材对该推论的支持','原有引文对该推论的支持','是否需补充未引资料','理由与证据','关系修订说明','评阅者','日期']
ENUMS={'关系边界处理':{'接受','需修订','不能判断'},'教材对该推论的支持':{'支持','部分支持','冲突','参考不足','不适用'},'原有引文对该推论的支持':{'引句充分','需其他实际所给上下文','与来源冲突','实际资料未支持','无实际教材资料','不能判断','不适用'},'是否需补充未引资料':{'需要','不需要','不能判断','不适用'}}
def rows(p):
    with Path(p).open(encoding='utf-8-sig',newline='')as f:
        r=csv.DictReader(f);columns=r.fieldnames;data=list(r)
    assert columns and len(columns)==len(set(columns))and all(None not in r and all(v is not None for v in r.values())for r in data),'Malformed CSV'
    return columns,data
def validate(root,file,slot):
    root=Path(root).resolve();assert slot in {'A','B'};manifest=json.loads((root/'manifest.json').read_text('utf8'))
    for rel,pin in manifest['files'].items():
        p=(root/rel).resolve();assert p.is_relative_to(root)and hashlib.sha256(p.read_bytes()).hexdigest()==pin,'Original evidence changed; use separate copy: '+rel
    columns,template=rows(root/f'reviewer_{slot}_inferences.csv');actualcolumns,data=rows(file);assert actualcolumns==columns,'Columns changed'
    expected={r['关系ID']:r for r in template};actual={r['关系ID']:r for r in data};assert len(actual)==len(data)==len(expected)and set(actual)==set(expected),'Missing, duplicate or unknown relation ID'
    filled=complete=revisions=0
    for rid,r in actual.items():
        assert all(r[k]==expected[rid][k]for k in columns if k not in RATINGS),'Evidence changed: '+rid
        scores={k:r[k].strip()for k in RATINGS}
        for k,allowed in ENUMS.items():assert not scores[k]or scores[k]in allowed,'Invalid label: '+k
        if scores['日期']:datetime.date.fromisoformat(scores['日期'])
        if not any(scores.values()):continue
        filled+=1
        if scores['关系边界处理']=='需修订':assert scores['关系修订说明'],'Revision needs explanation';revisions+=1
        if all(scores[k]for k in RATINGS if k!='关系修订说明'):complete+=1
    return dict(valid=True,relation_rows=len(data),rows_with_input=filled,rows_with_complete_required_fields=complete,boundary_revision_requests=revisions,independent_expert_completion_certified=False,identity_verified=False,semantic_correctness_certified=False,rows_are_not_extra_atomic_claim_samples=True,files_modified=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--file',type=Path,required=True);p.add_argument('--slot',choices=['A','B'],required=True);a=p.parse_args();print(json.dumps(validate(a.root,a.file,a.slot),ensure_ascii=False,indent=2))
