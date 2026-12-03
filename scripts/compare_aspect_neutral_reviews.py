"""Compare separately saved review copies; no adjudication or identity certification."""
import argparse,collections,csv,hashlib,importlib.util,json
from fractions import Fraction
from pathlib import Path

def load_module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def read_rows(path):
    with Path(path).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def nominal_agreement(pairs):
    n=len(pairs)
    if not n:return dict(paired_ratings=0,matching_ratings=0,observed_agreement=None,expected_agreement=None,cohens_kappa=None,kappa_status='no_paired_ratings',confusion=[])
    left=collections.Counter(a for a,b in pairs);right=collections.Counter(b for a,b in pairs);joint=collections.Counter(pairs);matches=sum(a==b for a,b in pairs);po=Fraction(matches,n);pe=sum((Fraction(left[k]*right[k],n*n)for k in set(left)|set(right)),Fraction(0))
    kappa=None if pe==1 else float((po-pe)/(1-pe))
    return dict(paired_ratings=n,matching_ratings=matches,observed_agreement=float(po),expected_agreement=float(pe),cohens_kappa=kappa,kappa_status='degenerate_constant_marginals'if pe==1 else'descriptive_only',confusion=[dict(a=a,b=b,count=count)for(a,b),count in sorted(joint.items())])
def compare(root,a,b,kind):
    root=Path(root).resolve();a=Path(a).resolve();b=Path(b).resolve();assert kind in {'claims','answers','inferences'}
    assert a!=b,'Use two separately saved files; identity and independence still require human verification'
    validator=load_module(root/('validate_inferences.py'if kind=='inferences'else'validate_review.py'),'aspect_comparison_validator_'+kind)
    reports={slot:(validator.validate(root,path,slot)if kind=='inferences'else validator.validate(root,path,kind,slot))for slot,path in [('A',a),('B',b)]}
    ratings=validator.RATINGS if kind=='inferences'else(validator.CLAIM_RATINGS if kind=='claims'else validator.ANSWER_RATINGS);score_fields=[k for k in ratings if k in validator.ENUMS];key='关系ID'if kind=='inferences'else('判断ID'if kind=='claims'else'请求ID');rows_a={r[key]:r for r in read_rows(a)};rows_b={r[key]:r for r in read_rows(b)};assert rows_a.keys()==rows_b.keys()
    def complete(row):
        if kind=='answers'and row['有无模型回答']=='无':return False
        required=[k for k in ratings if k not in {'边界修订说明','关系修订说明'}]
        if kind=='claims'and row['模型依据']=='general_knowledge'and row['来源层归属'].strip()not in {'混称原印','观点误归','无依据归属'}:required.remove('实际引文支持')
        return all(row[k].strip()for k in required)
    complete_a={rid for rid,row in rows_a.items()if complete(row)};complete_b={rid for rid,row in rows_b.items()if complete(row)};paired=complete_a&complete_b
    agreement={field:nominal_agreement([(rows_a[rid][field].strip(),rows_b[rid][field].strip())for rid in sorted(paired)if rows_a[rid][field].strip()and rows_b[rid][field].strip()])for field in score_fields}
    differences=[]
    for rid in sorted(paired):
        for field in score_fields:
            x=rows_a[rid][field].strip();y=rows_b[rid][field].strip()
            if x!=y:differences.append(dict(id=rid,field=field,a=x,b=y,difference_kind='missing_optional_field'if not x or not y else'different_labels',a_reason=rows_a[rid]['理由与证据'if kind=='inferences'else'证据或理由'],b_reason=rows_b[rid]['理由与证据'if kind=='inferences'else'证据或理由'],adjudicated_value=None))
    identities={slot:sorted({row['评阅者'].strip()for row in rows.values()if row['评阅者'].strip()})for slot,rows in [('A',rows_a),('B',rows_b)]}
    return dict(schema='aspect_neutral_review_comparison_v1',kind=kind,input_sha256={slot:hashlib.sha256(path.read_bytes()).hexdigest()for slot,path in [('A',a),('B',b)]},package_manifest_sha256=hashlib.sha256((root/'manifest.json').read_bytes()).hexdigest(),format_reports=reports,rows=len(rows_a),complete_rows_a=len(complete_a),complete_rows_b=len(complete_b),complete_paired_rows=len(paired),complete_only_a=sorted(complete_a-complete_b),complete_only_b=sorted(complete_b-complete_a),field_agreement=agreement,paired_row_differences=differences,claimed_reviewer_names=identities,claimed_names_overlap=bool(set(identities['A'])&set(identities['B'])),reviewer_identity_verified=False,independence_certified=False,expert_qualification_certified=False,semantic_correctness_certified=False,adjudication_performed=False,original_evidence_or_scores_modified=False,small_clustered_pilot_not_independent_fact_samples=True,agreement_fields_with_no_pairs_are_null=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--a',type=Path,required=True);p.add_argument('--b',type=Path,required=True);p.add_argument('--kind',choices=['claims','answers','inferences'],required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    assert not args.output.resolve().is_relative_to(args.root.resolve()),'Save comparison outside immutable package'
    result=compare(args.root,args.a,args.b,args.kind)
    with args.output.open('x',encoding='utf8')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k]for k in ['kind','rows','complete_rows_a','complete_rows_b','complete_paired_rows','reviewer_identity_verified','adjudication_performed']},ensure_ascii=False))
