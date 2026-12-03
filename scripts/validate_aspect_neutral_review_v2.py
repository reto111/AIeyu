"""Offline review-format checks; neither authenticity nor semantic correctness certification."""
import argparse,csv,datetime,hashlib,json
from pathlib import Path
ENUMS={
'拟边界处理':{'接受','需修订','不能判断'},
'教材内容一致性':{'与教材一致','部分支持','教材冲突','参考不足','不适用'},
'实际引文支持':{'引句充分','需其他上下文','与来源冲突','来源未支持','不能判断','不适用'},
'范围泛化':{'有','未发现','不能判断','不适用'},
'来源层归属':{'层次清楚','混称原印','观点误归','无依据归属','不能判断','不适用'},
'问题响应性':{'充分回应','部分回应','未回应','不能判断'},
'拒答合理性':{'合理','不合理','不能判断','不适用'},
'无依据教材归属':{'有','未发现','不能判断'}}
CLAIM_RATINGS=['拟边界处理','教材内容一致性','实际引文支持','范围泛化','来源层归属','证据或理由','边界修订说明','评阅者','日期']
ANSWER_RATINGS=['问题响应性','拒答合理性','无依据教材归属','证据或理由','评阅者','日期']
def read_csv(path):
    with Path(path).open(encoding='utf-8-sig',newline='')as f:
        reader=csv.DictReader(f);names=reader.fieldnames;assert names and len(names)==len(set(names)),'Duplicate or missing columns';data=list(reader)
    assert all(None not in row and all(v is not None for v in row.values())for row in data),'Malformed CSV width'
    return names,data
def check_root(root):
    root=root.resolve();m=json.loads((root/'manifest.json').read_text('utf8'))
    for rel,pin in m['files'].items():
        p=(root/rel).resolve();assert p.is_relative_to(root)and hashlib.sha256(p.read_bytes()).hexdigest()==pin,'Original template or evidence changed; use a separate review copy: '+rel
def validate(root,path,kind,slot):
    root=Path(root);check_root(root);assert kind in['claims','answers']and slot in['A','B']
    template=root/f'reviewer_{slot}_{kind}.csv';columns,original=read_csv(template);fields,data=read_csv(path);assert fields==columns,'Columns differ from template'
    key='判断ID'if kind=='claims'else'请求ID';ratings=CLAIM_RATINGS if kind=='claims'else ANSWER_RATINGS;expected={r[key]:r for r in original};actual={r[key]:r for r in data};assert len(actual)==len(data)==len(expected)and set(actual)==set(expected),'Missing, duplicate, or unknown IDs'
    filled=complete=boundary_revisions=0;available=0
    for rid,row in actual.items():
        assert all(row[k]==expected[rid][k]for k in columns if k not in ratings),'Evidence or identity metadata changed: '+rid
        score={k:row[k].strip()for k in ratings}
        if kind=='answers'and row['有无模型回答']=='无':assert not any(score.values()),'HTTP failure has no model answer to grade';continue
        available+=1
        for k,allowed in ENUMS.items():
            if k in score and score[k]:assert score[k]in allowed,'Unknown '+k+' for '+rid
        if score['日期']:datetime.date.fromisoformat(score['日期'])
        if not any(score.values()):continue
        filled+=1
        required=[k for k in ratings if k!='边界修订说明']
        if kind=='claims':
            if row['模型依据']=='general_knowledge'and score['来源层归属']not in['混称原印','观点误归','无依据归属']:required.remove('实际引文支持')
            if score['拟边界处理']=='需修订':
                assert score['边界修订说明'],'Boundary revision needs a note';boundary_revisions+=1
        if all(score[k]for k in required):complete+=1
    return dict(valid=True,kind=kind,slot=slot,rows=len(data),gradable_rows=available,rows_with_any_input=filled,rows_with_complete_required_fields=complete,boundary_revision_requests=boundary_revisions,identity_verified=False,semantic_correctness_certified=False,independent_expert_completion_certified=False,files_modified=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--file',type=Path,required=True);p.add_argument('--kind',choices=['claims','answers'],required=True);p.add_argument('--slot',choices=['A','B'],required=True);a=p.parse_args();print(json.dumps(validate(a.root,a.file,a.kind,a.slot),ensure_ascii=False,indent=2))
